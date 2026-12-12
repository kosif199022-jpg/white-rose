"""Animate authored watercolor brush paths as an ordered lossless PNG sequence."""
import argparse
from bisect import bisect_right
from io import BytesIO
import json
import math
from pathlib import Path
from zipfile import ZipFile

from PIL import Image, ImageDraw

from .watercolor_layers import _integer, composite

SCALE = 3


def _sample_path(points, distances, ratio):
    if ratio >= 1:
        return points
    amount = distances[-1] * ratio
    right = min(len(points) - 1, bisect_right(distances, amount))
    f = (amount - distances[right - 1]) / (distances[right] - distances[right - 1])
    p, q = points[right - 1], points[right]
    return points[:right] + [(p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f)]


def _mask(size, points, width):
    big = Image.new("L", (size[0] * SCALE, size[1] * SCALE))
    pen = ImageDraw.Draw(big)
    points = [(round(x * SCALE), round(y * SCALE)) for x, y in points]
    radius = width * SCALE / 2
    pen.line(points, fill=255, width=width * SCALE, joint="curve")
    for x, y in points:
        pen.ellipse((round(x - radius), round(y - radius),
                     round(x + radius), round(y + radius)), fill=255)
    return big.resize(size, Image.Resampling.LANCZOS)


def _compile(job):
    if not isinstance(job, dict):
        raise ValueError("expected a watercolor animation job")
    w, h = (_integer(job.get(k), k, 1, 960) for k in ("width", "height"))
    end = _integer(job.get("frames"), "frames", 2, 144)
    fps = _integer(job.get("fps"), "fps", 1, 60)
    strokes = job.get("strokes")
    if not isinstance(strokes, list) or not 1 <= len(strokes) <= 16:
        raise ValueError("expected 1..16 strokes")
    if w * h * end * len(strokes) > 190_000_000:
        raise ValueError("combined render budget exceeded")
    options = {k: job[k] for k in ("paper", "seed", "paper_grain") if k in job}
    size = (w, h)
    blank = Image.new("L", size)
    result = []
    for s in strokes:
        if not isinstance(s, dict):
            raise ValueError("expected a stroke object")
        start = _integer(s.get("start"), "start", 0, end - 2)
        finish = _integer(s.get("end"), "end", start + 1, end - 1)
        width = _integer(s.get("brush_px"), "brush_px", 1, 96)
        vertices = s.get("points")
        if not isinstance(vertices, list) or not 2 <= len(vertices) <= 200:
            raise ValueError("expected 2..200 stroke points")
        points, distances = [], [0.]
        for vertex in vertices:
            if not isinstance(vertex, list) or len(vertex) != 2:
                raise ValueError("point must be [x,y]")
            if any(type(v) not in (int, float) or not 0 <= v < side for v, side in zip(vertex, size)):
                raise ValueError("point lies outside canvas")
            pt = tuple(vertex)
            if points:
                step = math.dist(points[-1], pt)
                if step == 0:
                    raise ValueError("consecutive stroke points must differ")
                distances.append(distances[-1] + step)
            points.append(pt)
        result.append((start, finish, points, distances, width, s, _mask(size, points, width)))
    # Validate every pigment and paper option before opening the output ZIP.
    composite(size, [(blank, row[5]) for row in result], **options)
    return size, end, fps, blank, options, result


def _render(compiled, frame):
    size, count, _, blank, options, rows = compiled
    _integer(frame, "frame", 0, count - 1)
    layers = []
    for start, finish, points, distances, width, pigment, full in rows:
        if frame <= start:
            mask = blank
        elif frame >= finish:
            mask = full
        else:
            mask = _mask(size, _sample_path(points, distances, (frame - start) / (finish - start)), width)
        layers.append((mask, pigment))
    return composite(size, layers, **options)


def export(job, output):
    compiled = _compile(job)
    if output.suffix.lower() != ".zip":
        raise ValueError("choose a new .zip output")
    size, count, fps, *_ = compiled
    with output.open("xb") as stream, ZipFile(stream, mode="w") as archive:
        names = []
        for i in range(count):
            name = f"frame_{i:06d}.png"
            buf = BytesIO()
            _render(compiled, i).save(buf, format="PNG")
            archive.writestr(name, buf.getvalue())
            names.append(name)
        archive.writestr("manifest.json", json.dumps({"schema": "white-rose.watercolor-strokes.v1",
                         "width": size[0], "height": size[1], "fps": fps, "frames": names}))
    return count


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args(argv)
    try:
        with args.job.open("rb") as f:
            raw = f.read(1048577)
        if len(raw) > 1048576:
            raise ValueError("job exceeds 1 MiB")
        export(json.loads(raw), args.output)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"{exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
