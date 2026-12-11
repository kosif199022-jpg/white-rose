"""Composite pre-cut RGBA layers at one LayerForge pose into a transparent PNG."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import stat
import tempfile

from PIL import Image

from .layerforge import layerforge_at, layerforge_compile


_REQUIRED = {"title", "layers", "canvas", "duration_s"}
_OPTIONAL = {"parameters", "poses", "captions", "min_confidence", "max_binding_px"}
_INVALID = (
    "duplicate_layers", "duplicate_parameters", "duplicate_poses",
    "duplicate_z", "outside", "pivot_outside", "unknown_parents",
    "parent_cycles", "unknown_parameters", "pose_outside",
    "duplicate_pose_times", "large_bindings",
)


def render_pose(scene, assets, time_s, output):
    """Render exact-size layer crops with LayerForge's declared transform semantics."""
    if not isinstance(scene, dict) or not _REQUIRED <= scene.keys() <= _REQUIRED | _OPTIONAL:
        raise ValueError("expected LayerForge compiler fields")
    for key, limit in (("layers", 32), ("parameters", 64), ("poses", 64), ("captions", 256)):
        rows = scene.get(key, [])
        if not isinstance(rows, list) or len(rows) > limit:
            raise ValueError(f"invalid or too many {key}")
    output = Path(output)
    if output.suffix.lower() != ".png" or output.exists() or output.is_symlink():
        raise ValueError("choose a new PNG output")
    canvas = scene["canvas"]
    if not isinstance(canvas, dict):
        raise ValueError("expected canvas width and height")
    w, h = (canvas.get(key) for key in ("width", "height"))
    if not all(type(n) is int and 1 <= n <= 2048 for n in (w, h)):
        raise ValueError("canvas must be 1–2048 integer pixels per side")
    if w * h * len(scene["layers"]) > 48_000_000:
        raise ValueError("pose raster exceeds the preview budget")
    try:
        req = layerforge_compile(**scene)
        rows = req["layers"]
        if not rows or any(req["stats"][key] for key in _INVALID):
            raise ValueError("resolve layer geometry or pose diagnostics before exporting")
        if not isinstance(assets, dict) or set(assets) != {row["id"] for row in rows}:
            raise ValueError("provide exactly one PNG path per declared layer")
        pose = layerforge_at(time_s=time_s, **scene)
        transforms = {row["id"]: row for row in pose["transforms"]}
        result = Image.new("RGBA", (w, h))
        for row in rows:
            bx, by, bw, bh = row["bbox"]
            if not all(float(n).is_integer() for n in row["bbox"]):
                raise ValueError("crop bounds must be whole pixels")
            path = Path(assets[row["id"]])
            file_info = path.stat()
            if not stat.S_ISREG(file_info.st_mode) or file_info.st_size > 20 * 1024 * 1024:
                raise ValueError("layer input must be a regular PNG no larger than 20 MiB")
            with Image.open(path, formats=["PNG"]) as source:
                if source.size != (int(bw), int(bh)) or source.n_frames != 1:
                    raise ValueError("layer PNG dimensions must match the declared crop")
                if "A" not in source.getbands() and "transparency" not in source.info:
                    raise ValueError("every layer PNG must include alpha")
                crop = source.convert("RGBA")
            px, py = row["pivot"]
            tr = transforms[row["id"]]
            x, y = tr["pivot_moved"]
            a = math.radians(tr["rot_deg"])
            c, s = math.cos(a), math.sin(a)
            # Inverse mapping: output in canvas space, input in crop space.
            matrix = (c, s, px - bx - c*x - s*y, -s, c, py - by + s*x - c*y)
            result.alpha_composite(crop.transform(
                (w, h), Image.Transform.AFFINE, matrix, Image.Resampling.BICUBIC))
        with tempfile.TemporaryDirectory(prefix=".layerforge-", dir=output.parent) as folder:
            preview = Path(folder, "preview.png")
            result.save(preview, format="PNG")
            with Image.open(preview, formats=["PNG"]) as still:
                if still.mode != "RGBA" or still.size != (w, h) or still.tobytes() != result.tobytes():
                    raise ValueError("encoded PNG verification failed")
            digest = hashlib.sha256(preview.read_bytes()).hexdigest()
            os.link(preview, output)
    except (KeyError, TypeError, OverflowError, Image.DecompressionBombError) as exc:
        raise ValueError("invalid layer or pose input") from exc
    return {"width": w, "height": h, "time_s": pose["t"], "layers": len(rows),
            "sha256": digest, "plan_sha256": req["sha256"]}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job", type=Path, help="JSON containing scene and assets")
    parser.add_argument("output", type=Path)
    parser.add_argument("--at", type=float, required=True, help="sample time in seconds")
    args = parser.parse_args(argv)
    try:
        with args.job.open("rb") as source:
            raw = source.read(1024 * 1024 + 1)
        if len(raw) > 1024 * 1024:
            raise ValueError("job JSON exceeds 1 MiB")
        job = json.loads(raw)
        if not isinstance(job, dict) or set(job) != {"scene", "assets"} or not isinstance(job["assets"], dict):
            raise ValueError("expected scene and assets in the job")
        folder = args.job.resolve().parent
        assets = {}
        for layer_id, path in job["assets"].items():
            if not isinstance(path, str) or Path(path).is_absolute():
                raise ValueError("asset must be relative to the job")
            image = (folder / path).resolve()
            if not image.is_relative_to(folder):
                raise ValueError("asset must stay inside the job directory")
            assets[layer_id] = image
        proof = render_pose(job["scene"], assets, args.at, args.output)
    except (ValueError, OSError) as exc:
        parser.exit(2, f"layerforge-export: {exc}\n")
    print(json.dumps(proof))


if __name__ == "__main__":
    main()
