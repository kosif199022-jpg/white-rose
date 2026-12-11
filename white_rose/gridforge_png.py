"""Recover a native pixel grid from an aligned upscaled PNG."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import tempfile

from PIL import Image

from .gridforge import gridforge_compile, GRIDFORGE_MAX_ITEMS


def recover_png(source, output, palette, *, cell, snap="majority",
                max_snap_error=0.25, max_quantise_distance=96, alpha_threshold=128):
    """Recover an explicitly sized grid, quantize, and verify the decoded image."""
    source, output = Path(source), Path(output)
    if output.suffix.lower() != ".png" or output.exists() or output.is_symlink():
        raise ValueError("choose a new PNG output")
    if type(cell) is not int or cell < 1:
        raise ValueError("cell must be a positive integer")
    if snap not in ("majority", "centre"):
        raise ValueError("snap must be majority or centre")
    if not isinstance(palette, dict) or not 1 <= len(palette) <= 64 or any(
        not isinstance(key, str) or not key or key != key.strip()
        or not isinstance(value, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", value)
        for key, value in palette.items()
    ):
        raise ValueError("palette must map 1–64 nonempty IDs to #RRGGBB")
    if type(alpha_threshold) is not int or not 1 <= alpha_threshold <= 255:
        raise ValueError("alpha threshold must be an integer from 1 to 255")
    source_info = source.stat()
    if not stat.S_ISREG(source_info.st_mode) or source_info.st_size > 8 * 1024 * 1024:
        raise ValueError("source must be a regular PNG no larger than 8 MiB")
    try:
        with Image.open(source, formats=["PNG"]) as png:
            w, h = png.size
            if w * h > GRIDFORGE_MAX_ITEMS or png.n_frames != 1:
                raise ValueError("source must be a still of at most 65,536 pixels")
            if w % cell or h % cell:
                raise ValueError("source sides must be divisible by cell; no implicit crop")
            rgba = png.convert("RGBA").tobytes()
    except Image.DecompressionBombError as exc:
        raise ValueError("source must be a still of at most 65,536 pixels") from exc
    pixels = [
        tuple(rgba[i:i+4]) if rgba[i+3] else None for i in range(0, len(rgba), 4)
    ]
    rows = [pixels[i:i+w] for i in range(0, len(pixels), w)]
    plan = gridforge_compile(
        "native-grid", [{"id": "sprite", "cell": cell, "snap": snap, "rows": rows}], 1.0,
        palette=[{"id": key, "colour": palette[key]} for key in sorted(palette)],
        max_snap_error=max_snap_error, max_quantise_distance=max_quantise_distance,
        alpha_threshold=alpha_threshold,
    )
    stats = plan["stats"]
    if stats["over_snap"] or stats["over_quantise"]:
        raise ValueError("recovery exceeds snap or palette tolerance")
    sprite = plan["sprites"][0]
    colours = {row["id"]: (*row["rgb"], 255) for row in plan["palette"]}
    size = (sprite["native_w"], sprite["native_h"])
    result = Image.new("RGBA", size)
    result.putdata([colours[k] if k is not None else (0, 0, 0, 0)
                    for line in sprite["quantised"] for k in line])
    with tempfile.TemporaryDirectory(prefix=".gridforge-", dir=output.parent) as directory:
        preview = Path(directory, "sprite.png")
        result.save(preview, format="PNG")
        with Image.open(preview, formats=["PNG"]) as decoded:
            if decoded.size != size or decoded.mode != "RGBA" or decoded.tobytes() != result.tobytes():
                raise ValueError("decoded PNG does not match the recovered grid")
        digest = hashlib.sha256(preview.read_bytes()).hexdigest()
        os.link(preview, output)
    return {"width": size[0], "height": size[1], "cell": cell,
            "snap_error": stats["snap_error"], "max_quantise_distance": stats["max_quantise_distance"],
            "transparent_cells": stats["transparent_cells"], "sha256": digest}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("palette", type=Path, help="JSON mapping color IDs to #RRGGBB")
    parser.add_argument("output", type=Path)
    parser.add_argument("--cell", required=True, type=int)
    parser.add_argument("--snap", choices=("majority", "centre"), default="majority")
    parser.add_argument("--max-snap-error", type=float, default=0.25)
    parser.add_argument("--max-quantise-distance", type=float, default=96)
    parser.add_argument("--alpha-threshold", type=int, default=128)
    args = parser.parse_args(argv)
    try:
        with args.palette.open("rb") as file:
            raw = file.read(16 * 1024 + 1)
        if len(raw) > 16 * 1024:
            raise ValueError("palette JSON exceeds 16 KiB")
        result = recover_png(
            args.source, args.output, json.loads(raw), cell=args.cell, snap=args.snap,
            max_snap_error=args.max_snap_error, max_quantise_distance=args.max_quantise_distance,
            alpha_threshold=args.alpha_threshold,
        )
    except (ValueError, OSError) as exc:
        parser.exit(2, f"gridforge-png: {exc}\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
