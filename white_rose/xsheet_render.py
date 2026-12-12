"""Render prepared PNG drawings through a White Rose exposure sheet."""
import argparse
from io import BytesIO
import json
import math
from pathlib import Path
import subprocess
from tempfile import TemporaryFile
from zipfile import ZipFile

from PIL import Image

from .xsheet import xsheet_compile

MAX_FRAMES = 720
MAX_TOTAL_PIXELS = 160_000_000
BLOCKING_KEYS = (
    "bad_layers", "bad_segments", "duplicate_layers", "duplicate_segments",
    "unknown_layer_segments", "unknown_drawings", "timeline_outside", "overlaps",
    "no_layers", "no_segments",
)


def _compile(job):
    if not isinstance(job, dict):
        raise ValueError("expected an X-sheet job object")
    count = job.get("fps", 24)
    duration = job.get("duration_s")
    if type(count) is not int or not 1 <= count <= 120:
        raise ValueError("fps must be an integer from 1 to 120")
    if (type(duration) not in (int, float) or not 0 < duration <= MAX_FRAMES
            or not 1 <= round(duration * count) <= MAX_FRAMES):
        raise ValueError("render must contain 1 to 720 frames")
    layers = job.get("layers")
    segments = job.get("segments")
    if (not isinstance(layers, list) or not 1 <= len(layers) <= 16
            or not isinstance(segments, list) or not 1 <= len(segments) <= 512):
        raise ValueError("render requires 1–16 layers and 1–512 segments")
    for segment in segments:
        if not isinstance(segment, dict):
            raise ValueError("invalid segment object")
        if segment.get("kind") == "tween":
            raise ValueError("tween needs prepared in-between drawings; use a sequence")
    plan = xsheet_compile(job.get("title"), layers, segments, duration, fps=count)
    rejected = [k for k in BLOCKING_KEYS if plan["stats"][k]]
    if rejected:
        raise ValueError("invalid X-sheet: " + ", ".join(rejected))
    return plan


def _load_assets(assets, plan, root):
    if not isinstance(assets, dict):
        raise ValueError("assets must map layer and drawing IDs to local PNGs")
    keys = {(layer, name) for row in plan["frames"] for layer, name in row["layers"].items()
            if name is not None}
    if not 1 <= len(keys) <= 256:
        raise ValueError("render requires 1–256 used drawings")
    drawings = {}
    size = None
    for layer, name in sorted(keys):
        files = assets.get(layer)
        ref = files.get(name) if isinstance(files, dict) else None
        if not isinstance(ref, str) or not ref:
            raise ValueError(f"missing asset for {layer}/{name}")
        path = (root / ref).resolve()
        if not path.is_relative_to(root) or not path.is_file() or path.suffix.lower() != ".png":
            raise ValueError(f"asset for {layer}/{name} must be a local PNG inside the project")
        with Image.open(path, formats=["PNG"]) as source:
            w, h = source.size
            if w > 4096 or h > 4096 or w * h > 8_500_000 or source.is_animated:
                raise ValueError("assets must be single PNG frames of supported dimensions")
            if size is None:
                size = source.size
                if w * h * (len(keys) + len(plan["frames"])) > MAX_TOTAL_PIXELS:
                    raise ValueError("project exceeds the render pixel budget")
            elif source.size != size:
                raise ValueError("all asset PNGs must share canvas dimensions")
            drawings[layer, name] = source.convert("RGBA")
    return drawings, size


def _composites(plan, drawings, size):
    bottom_to_top = [layer["id"] for layer in plan["layers"]]
    for row in plan["frames"]:
        composite = Image.new("RGBA", size)
        for layer in bottom_to_top:
            name = row["layers"].get(layer)
            if name is None:
                continue
            xy = row["pegbar"].get(layer, (0, 0))
            if len(xy) != 2 or not all(math.isfinite(x) for x in xy):
                raise ValueError("invalid pegbar position")
            pos = tuple(round(x) for x in xy)
            if all(abs(x) < bound for x, bound in zip(pos, size)):
                composite.alpha_composite(drawings[layer, name], dest=pos)
        yield composite


def _write_png_sequence(output, frames, report):
    # Use fixed entry names; ZIP paths never come from the job or assets.
    with output.open("xb") as target:
        try:
            with ZipFile(target, "w") as archive:
                for index, composite in enumerate(frames, 1):
                    png = BytesIO()
                    composite.save(png, format="PNG")
                    archive.writestr(f"frames/frame-{index:06d}.png", png.getvalue())
                archive.writestr("sequence.json", json.dumps(report, ensure_ascii=False))
        except Exception:
            target.close()
            output.unlink(missing_ok=True)
            raise


def export_xsheet(job, output, *, asset_root):
    """Write a new transparent FFV1 master or PNG sequence ZIP."""
    output = Path(output)
    kind = output.suffix.lower()
    if kind not in (".mkv", ".zip") or output.exists():
        raise ValueError("pick a new .mkv or .zip output")
    plan = _compile(job)
    drawings, size = _load_assets(job.get("assets"), plan, Path(asset_root).resolve())
    frames = _composites(plan, drawings, size)
    n = len(plan["frames"])
    fps = plan["fps"]
    report = {
        "frames": n, "fps": fps, "duration_s": n / fps, "canvas": list(size),
        "codec": "png" if kind == ".zip" else "ffv1",
        "alpha": True, "xsheet_sha256": plan["sha256"],
    }
    if kind == ".zip":
        _write_png_sequence(output, frames, report)
        return report

    cmd = [
        "ffmpeg", "-nostdin", "-v", "error", "-xerror",
        "-f", "rawvideo", "-pixel_format", "rgba", "-video_size",
        f"{size[0]}x{size[1]}", "-framerate", str(fps), "-i", "pipe:0",
        "-c:v", "ffv1", "-level", "3", "-pix_fmt", "bgra",
        "-threads:v", "1", "-f", "matroska", "pipe:1",
    ]
    with TemporaryFile() as raw:
        for composite in frames:
            raw.write(composite.tobytes())
        raw.seek(0)
        # Reserve a brand-new path; on encoder failure remove only this file.
        with output.open("xb") as target:
            try:
                subprocess.run(cmd, stdin=raw, stdout=target, stderr=subprocess.PIPE,
                               check=True, timeout=120)
            except (OSError, subprocess.SubprocessError) as exc:
                target.close()
                output.unlink(missing_ok=True)
                raise ValueError("FFmpeg could not encode the transparent master") from exc
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args(argv)
    try:
        with args.job.open("rb") as src:
            raw = src.read(524_289)
        if len(raw) > 524_288:
            raise ValueError("job JSON exceeds 512 KiB")
        job = json.loads(raw)
        report = export_xsheet(job, args.output, asset_root=args.job.resolve().parent)
        print(json.dumps(report, ensure_ascii=False))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
