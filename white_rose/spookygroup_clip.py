"""Render procedural movement of pre-cut sprite layers into a silent MP4."""
from __future__ import annotations

import argparse
from fractions import Fraction
import json
import math
import os
from pathlib import Path
import stat
import subprocess
import tempfile

from PIL import Image, ImageColor

from .spookygroup import spookygroup_compile
from .tooncraft_export import _encode


_REQUIRED = {"title", "parts", "groups", "duration_s"}
_OPTIONAL = {"captions", "fps"}
_INVALID = ("conflicts", "timeline_outside", "duplicate_parts", "duplicate_groups",
            "duplicate_targets", "unknown_kinds", "unknown_easings", "unknown_parts",
            "unknown_parents", "parent_cycle", "invalid_amplitudes", "aliasing_periods")


def render_clip(scene, assets, output, *, size, background="#132137"):
    if not isinstance(scene, dict) or not _REQUIRED <= scene.keys() <= _REQUIRED | _OPTIONAL:
        raise ValueError("expected a procedural group scene")
    if not isinstance(size, (list, tuple)) or len(size) != 2 or not all(
            type(n) is int and 2 <= n <= 1280 and n % 2 == 0 for n in size):
        raise ValueError("canvas needs even dimensions from 2 to 1280")
    w, h = size
    fps = scene.get("fps", 30)
    seconds = scene["duration_s"]
    if (type(fps) is not int or not 1 <= fps <= 60 or type(seconds) not in (int, float)
            or not 0 < seconds <= 20):
        raise ValueError("invalid preview duration or frame rate")
    n = round(fps * seconds)
    if not 1 <= n <= 240 or abs(n / fps - seconds) > 1e-9:
        raise ValueError("preview must use 1–240 whole video frames")
    for key, limit in (("parts", 16), ("groups", 64), ("captions", 256)):
        rows = scene.get(key, [])
        if rows is not None and (not isinstance(rows, list) or len(rows) > limit):
            raise ValueError(f"invalid or too many {key}")
    if not scene["parts"] or n * w * h * len(scene["parts"]) > 90_000_000:
        raise ValueError("preview exceeds the raster budget")
    output = Path(output)
    if output.suffix.lower() != ".mp4" or output.exists() or output.is_symlink():
        raise ValueError("choose a new MP4 output")
    color = ImageColor.getrgb(background)
    if len(color) != 3:
        raise ValueError("MP4 background needs an opaque color")

    plan = spookygroup_compile(**scene)
    if any(plan["stats"][key] for key in _INVALID):
        raise ValueError("resolve procedural group diagnostics before rendering")
    ids = {p["id"] for p in plan["parts"]}
    if not isinstance(assets, dict) or set(assets) != ids:
        raise ValueError("provide exactly one asset per part")
    sprites = {}
    for part in plan["parts"]:
        pid = part["id"]
        item = assets[pid]
        if not isinstance(item, dict) or set(item) != {"path", "origin"}:
            raise ValueError("asset needs a PNG path and its canvas origin")
        origin = item["origin"]
        if (not isinstance(origin, (list, tuple)) or len(origin) != 2
                or not all(type(i) is int and i >= 0 for i in origin)):
            raise ValueError("asset origin must be two nonnegative canvas pixels")
        ox, oy = origin
        path = Path(item["path"])
        file = path.stat()
        if not stat.S_ISREG(file.st_mode) or file.st_size > 16 * 1024 * 1024:
            raise ValueError("asset must be a regular PNG no larger than 16 MiB")
        try:
            with Image.open(path, formats=["PNG"]) as image:
                if image.n_frames != 1 or ox+image.width > w or oy+image.height > h:
                    raise ValueError("asset must be a PNG still initially inside the canvas")
                if "A" not in image.getbands() and "transparency" not in image.info:
                    raise ValueError("asset PNG needs alpha")
                sprites[pid] = (image.convert("RGBA"), ox, oy)
        except Image.DecompressionBombError as exc:
            raise ValueError("oversized asset PNG") from exc

    if len(plan["frames"]) != n + 1:
        raise ValueError("compiler and render clock disagree")
    try:
        with tempfile.TemporaryDirectory(prefix=".spooky-clip-", dir=output.parent) as folder:
            raw, movie = Path(folder, "frames.rgb"), Path(folder, "clip.mp4")
            with raw.open("wb") as stream:
                # Compiler includes a terminal sample at exactly duration_s.
                for frame in plan["frames"][:-1]:
                    canvas = Image.new("RGBA", (w, h), (*color, 255))
                    for part in plan["parts"]:
                        pid = part["id"]
                        tr = frame["transforms"][pid]
                        zoom = tr["world_scale"]
                        if not 0.0625 <= zoom <= 16:
                            raise ValueError("world scale is outside the preview range")
                        px, py = part["pivot"]
                        x, y = px + tr["world_dx"], py + tr["world_dy"]
                        r = math.radians(tr["world_rotation_deg"])
                        c, s = math.cos(r)/zoom, math.sin(r)/zoom
                        crop, ox, oy = sprites[pid]
                        matrix = c, s, px-ox-c*x-s*y, -s, c, py-oy+s*x-c*y
                        canvas.alpha_composite(crop.transform(
                            (w, h), Image.Transform.AFFINE, matrix, Image.Resampling.BICUBIC))
                    stream.write(canvas.convert("RGB").tobytes())
            _encode("ffmpeg", ["-v", "error", "-nostdin", "-xerror", "-f", "rawvideo",
                               "-pixel_format", "rgb24", "-video_size", f"{w}x{h}",
                               "-framerate", str(fps), "-i", str(raw), "-an", "-c:v", "libx264",
                               "-threads", "2", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(movie)])
            streams = json.loads(_encode("ffprobe", [
                "-v", "error", "-count_frames", "-show_entries",
                "stream=codec_type,width,height,nb_read_frames,avg_frame_rate",
                "-of", "json", str(movie)]))["streams"]
            if len(streams) != 1:
                raise ValueError("export has an unexpected additional stream")
            proof = streams[0]
            if (proof["codec_type"], proof["width"], proof["height"], int(proof["nb_read_frames"]),
                Fraction(proof["avg_frame_rate"])) != ("video", w, h, n, fps):
                raise ValueError("exported clip differs from the declared clock or canvas")
            os.link(movie, output)
    except subprocess.SubprocessError as exc:
        raise ValueError("could not encode or verify the procedural clip") from exc
    return {"frames": n, "fps": fps, "width": w, "height": h, "plan_sha256": plan["sha256"]}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args(argv)
    try:
        with args.job.open("rb") as source:
            raw = source.read(1024 * 1024 + 1)
        if len(raw) > 1024 * 1024:
            raise ValueError("job JSON exceeds 1 MiB")
        data = json.loads(raw)
        needed = {"scene", "assets", "size"}
        if not isinstance(data, dict) or not needed <= data.keys() <= needed | {"background"}:
            raise ValueError("job needs scene, assets and size")
        if not isinstance(data["assets"], dict):
            raise ValueError("assets must map part IDs to images")
        root = args.job.resolve().parent
        for item in data["assets"].values():
            if not isinstance(item, dict) or not isinstance(item.get("path"), str):
                raise ValueError("asset requires a relative path")
            relative = Path(item["path"])
            path = (root / relative).resolve()
            if relative.is_absolute() or not path.is_relative_to(root):
                raise ValueError("asset path must stay inside the job directory")
            item["path"] = path
        proof = render_clip(output=args.output, **data)
    except (ValueError, OSError, TypeError) as exc:
        parser.exit(2, f"spookygroup-clip: {exc}\n")
    print(json.dumps(proof))


if __name__ == "__main__":
    main()
