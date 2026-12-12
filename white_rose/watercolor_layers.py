"""Original deterministic watercolor-style compositing from prepared PNG coverage masks."""
import argparse
from io import BytesIO
import json
from pathlib import Path
import random
import re

from PIL import Image, ImageChops, ImageFilter

PIXEL_CAP = 2_500_000
FILE_CAP = 12 * 1024 * 1024


def _integer(value, name, low, high):
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f"{name} must be an integer in {low}..{high}")
    return value


def _color(value):
    if not isinstance(value, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", value):
        raise ValueError("colors must use #RRGGBB")
    return tuple(int(value[i:i + 2], 16) for i in (1, 3, 5))


def _scale(image, factor):
    return image.point([(v * factor + 127) // 255 for v in range(256)])


def composite(size, layers, *, paper="#f2e8d6", seed=0, paper_grain=10):
    """Return RGB paper with ordered subtractive-looking pigment; never redraw masks."""
    if len(size) != 2:
        raise ValueError("size must be width and height")
    width, height = (_integer(v, "dimension", 1, 2560) for v in size)
    if width * height > PIXEL_CAP:
        raise ValueError("canvas too large")
    if not 1 <= len(layers) <= 24:
        raise ValueError("expected 1..24 pigment layers")
    seed = _integer(seed, "seed", 0, 2**32 - 1)
    paper_grain = _integer(paper_grain, "paper_grain", 0, 64)
    color = _color(paper)
    noise = Image.frombytes("L", (width, height), random.Random(seed).randbytes(width * height))
    out = Image.merge("RGB", tuple(noise.point([
        max(0, min(255, c + ((v - 128) * paper_grain) // 128)) for v in range(256)
    ]) for c in color))
    for mask, options in layers:
        if not isinstance(options, dict) or mask.mode != "L" or mask.size != (width, height):
            raise ValueError("each layer requires options and a full-size L mask")
        pigment = _color(options.get("pigment"))
        density = _integer(options.get("density", 96), "density", 0, 255)
        rim_strength = _integer(options.get("rim_strength", 56), "rim_strength", 0, 255)
        width_px = _integer(options.get("rim_width", 2), "rim_width", 1, 5)
        granulation = _integer(options.get("granulation", 42), "granulation", 0, 128)
        fill = _scale(mask, density)
        if rim_strength:
            inner = mask.filter(ImageFilter.MinFilter(width_px * 2 + 1))
            edge = ImageChops.subtract(mask, inner)
            fill = ImageChops.add(fill, _scale(edge, rim_strength))
        if granulation:
            textured = noise.point([255 - granulation + (v * granulation + 127) // 255 for v in range(256)])
            fill = ImageChops.multiply(fill, textured)
        stain = ImageChops.multiply(out, Image.new("RGB", out.size, pigment))
        out = Image.composite(stain, out, fill)
    return out


def load_job(job, root):
    if not isinstance(job, dict):
        raise ValueError("expected watercolor job object")
    size = tuple(_integer(job.get(k), k, 1, 2560) for k in ("width", "height"))
    if size[0] * size[1] > PIXEL_CAP:
        raise ValueError("canvas too large")
    layers = job.get("layers")
    if not isinstance(layers, list) or not 1 <= len(layers) <= 24:
        raise ValueError("expected 1..24 pigment layers")
    masks = []
    for layer in layers:
        name = layer.get("mask") if isinstance(layer, dict) else None
        if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,80}[.]png", name):
            raise ValueError("each mask must be a local PNG basename")
        file = root / name
        if file.is_symlink() or not file.is_file():
            raise ValueError(f"not a regular mask file: {name}")
        with file.open("rb") as fh:
            raw = fh.read(FILE_CAP + 1)
        if len(raw) > FILE_CAP:
            raise ValueError("mask file is larger than 12 MiB")
        with Image.open(BytesIO(raw), formats=["PNG"]) as image:
            if image.size != size or getattr(image, "is_animated", False):
                raise ValueError(f"wrong size or animated mask: {name}")
            if image.mode not in ("L", "RGBA"):
                raise ValueError(f"expected L coverage or RGBA alpha: {name}")
            image.load()
            mask = image.copy() if image.mode == "L" else image.getchannel("A")
        masks.append((mask, layer))
    return composite(size, masks, paper=job.get("paper", "#f2e8d6"),
                     seed=job.get("seed", 0), paper_grain=job.get("paper_grain", 10))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job", type=Path)
    parser.add_argument("assets", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args(argv)
    try:
        with args.job.open("rb") as f:
            raw = f.read(65537)
        if len(raw) > 65536 or args.output.suffix.lower() != ".png":
            raise ValueError("expected a job under 64 KiB and new PNG output")
        rendered = load_job(json.loads(raw), args.assets)
        with args.output.open("xb") as f:
            rendered.save(f, format="PNG")
    except (OSError, ValueError, Image.DecompressionBombError) as exc:
        parser.exit(2, f"{exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
