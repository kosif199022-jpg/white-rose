"""Export a PixVec pixel-layer sequence as lossless, transparent APNG."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile

from PIL import Image, ImageColor, ImageDraw

from .pixvec import pixvec_compile

_REQUIRED = {"title", "layers", "palette", "duration_s", "frames"}
_OPTIONAL = {"captions", "min_merge_ratio"}
_INVALID = ("duplicate_layers", "duplicate_frames", "duplicate_z",
            "mismatched_dims", "unknown_chars", "unknown_frame_layers",
            "frame_outside", "frame_overlaps", "clipped_offsets")


def _milliseconds(seconds):
    value = seconds * 1000
    if abs(value - round(value)) > 0.000001:
        raise ValueError("APNG frame boundaries must use whole milliseconds")
    return round(value)


def export_apng(scene, output, *, scale=1):
    """Sample declared frames exactly; no resize smoothing or timing estimates."""
    if not isinstance(scene, dict) or not _REQUIRED <= scene.keys() <= _REQUIRED | _OPTIONAL:
        raise ValueError("expected PixVec compiler fields and a declared frame sequence")
    for key, limit in (("layers", 16), ("frames", 60), ("captions", 120)):
        rows = scene.get(key, [])
        if not isinstance(rows, list) or len(rows) > limit:
            raise ValueError(f"invalid or too many {key}")
    if not scene["layers"] or not scene["frames"]:
        raise ValueError("layers and frames cannot be empty")
    if not isinstance(scene["palette"], dict) or len(scene["palette"]) > 128:
        raise ValueError("a locked palette of at most 128 entries is required")
    for layer in scene["layers"]:
        rows = layer.get("rows") if isinstance(layer, dict) else None
        if not isinstance(rows, list) or not 1 <= len(rows) <= 128 or any(
                not isinstance(row, str) or not 1 <= len(row) <= 128 for row in rows):
            raise ValueError("pixel layers must be rows of at most 128 by 128 cells")
    if type(scale) is not int or not 1 <= scale <= 12:
        raise ValueError("scale must be an integer from 1 to 12")
    output = Path(output)
    if output.suffix.lower() not in {".png", ".apng"} or output.exists() or output.is_symlink():
        raise ValueError("choose a new PNG or APNG output")
    req = pixvec_compile(**scene)
    stats = req["stats"]
    if not stats["area_exact"] or any(stats[k] for k in _INVALID):
        raise ValueError("resolve PixVec layer and frame diagnostics before export")
    w, h = (req["canvas"][k] for k in ("width", "height"))
    size = (w * scale, h * scale)
    if not w or not h or size[0]*size[1]*len(req["frames"]) > 16_000_000:
        raise ValueError("animation exceeds the APNG canvas budget")
    cursor = 0
    images, delays = [], []
    for frame in sorted(req["frames"], key=lambda row: row["at_s"]):
        start, end = (_milliseconds(frame[k]) for k in ("at_s", "end_s"))
        delay = end - start
        if start != cursor or not 1 <= delay <= 60_000:
            raise ValueError("frames must cover the timeline continuously with valid delays")
        cursor = end
        image = Image.new("RGBA", (w, h))
        for row in req["layers"]:
            alpha = round(row["opacity"] * 255)
            if not alpha:
                continue
            dx, dy = frame["offsets"].get(row["id"], (0, 0))
            layer = Image.new("RGBA", (w, h))
            draw = ImageDraw.Draw(layer)
            for rect in row["rects"]:
                x, y = rect["x"] + dx, rect["y"] + dy
                draw.rectangle((x, y, x+rect["w"]-1, y+rect["h"]-1),
                               fill=(*ImageColor.getrgb(rect["colour"]), alpha))
            image.alpha_composite(layer)
        if scale != 1:
            image = image.resize(size, Image.Resampling.NEAREST)
        if images and image.tobytes() == images[-1].tobytes():
            delays[-1] += delay
            if delays[-1] > 65_535:
                raise ValueError("combined identical APNG delay exceeds 65.535 seconds")
        else:
            images.append(image)
            delays.append(delay)
    if cursor != _milliseconds(req["duration_s"]):
        raise ValueError("frames do not cover the declared duration")
    if len(images) < 2:
        raise ValueError("the animation must contain at least two visually different frames")
    with tempfile.TemporaryDirectory(prefix=".pixvec-", dir=output.parent) as folder:
        path = Path(folder, "preview.png")
        images[0].save(path, format="PNG", save_all=True, append_images=images[1:],
                       duration=delays, disposal=0, blend=0, loop=0)
        with Image.open(path, formats=["PNG"]) as decoded:
            if decoded.n_frames != len(images) or decoded.size != size:
                raise ValueError("decoded APNG does not match the frame plan")
            for i, image in enumerate(images):
                decoded.seek(i)
                if decoded.info.get("duration") != delays[i] or decoded.convert("RGBA").tobytes() != image.tobytes():
                    raise ValueError(f"decoded APNG pixels or delay differ on frame {i}")
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        os.link(path, output)
    return {"width": size[0], "height": size[1], "frames": len(images),
            "duration_ms": cursor, "sha256": digest, "plan_sha256": req["sha256"]}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scene", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--scale", type=int, default=1)
    args = parser.parse_args(argv)
    try:
        with args.scene.open("rb") as file:
            raw = file.read(1024 * 1024 + 1)
        if len(raw) > 1024 * 1024:
            raise ValueError("scene JSON exceeds 1 MiB")
        result = export_apng(json.loads(raw), args.output, scale=args.scale)
    except (ValueError, OSError, TypeError, OverflowError) as exc:
        parser.exit(2, f"pixvec-apng: {exc}\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
