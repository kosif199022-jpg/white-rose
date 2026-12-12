"""Build a before/after pixel review board for changes outside an edit scope."""
import argparse
from io import BytesIO
import json
from pathlib import Path

from PIL import Image, ImageDraw

from .edit_region import audit

_TILE = (160, 96)
_X = (8, 180, 352)
_HIT = (255, 102, 83)
_BG = (19, 24, 33)
_FG = (237, 242, 250)


def _crop(size, box):
    origins = []
    for extent, tile, start, end in zip(size, _TILE, box[:2], box[2:]):
        # Include the leading edge when a violation is larger than the crop.
        center = (start + end) // 2 if end - start <= tile else start + tile // 2
        origins.append(max(0, min(extent - tile, center - tile // 2)))
    x, y = origins
    return x, y, min(size[0], x + _TILE[0]), min(size[1], y + _TILE[1])


def _flatten(img):
    return Image.alpha_composite(Image.new("RGBA", img.size, (51, 61, 76, 255)), img).convert("RGB")


def review(before, after, rectangle, *, allowed_frames=None, tolerance=0, limit=12):
    """Audit all frames, with at most limit detail crops from the first failed frames."""
    if type(limit) is not int or not 1 <= limit <= 24:
        raise ValueError("review frame limit must be 1–24")
    rows = []

    def capture(finding, a, b, mask):
        if len(rows) >= limit:
            return
        crop = _crop(a.size, finding["outside_bbox_xyxy"])
        original, edited = _flatten(a.crop(crop)), _flatten(b.crop(crop))
        reveal = edited.copy()
        reveal.paste(_HIT, (0, 0, reveal.width, reveal.height), mask.crop(crop))
        rows.append((finding, crop, original, edited, reveal))

    result = audit(before, after, rectangle, allowed_frames=allowed_frames,
                   tolerance=tolerance, on_violation=capture)
    result["review_frames"] = [row[0]["frame"] for row in rows]
    omitted = len(result["violations"]) - len(rows)
    result["omitted_review_frames"] = omitted
    if not rows:
        return result, None

    board = Image.new("RGB", (520, 56 + 128*len(rows)), _BG)
    draw = ImageDraw.Draw(board)
    draw.text((8, 6), "EDIT REVIEW   /   RED = OUTSIDE SCOPE", fill=_FG)
    draw.text((8, 23), f"{len(result['violations'])} failed frames    |    {omitted} not shown", fill=_FG)
    for x, title in zip(_X, ("BEFORE", "AFTER", "LEAKAGE")):
        draw.text((x, 42), title, fill=_FG)
    for n, (finding, crop, *tiles) in enumerate(rows):
        y = 68 + 128*n
        for x, tile in zip(_X, tiles):
            draw.rectangle((x, y, x+159, y+95), fill=(36, 44, 57))
            board.paste(tile, (x, y))
        footer = (f"F{finding['frame']:06d}  /  {finding['outside_pixels']} outside pixels"
                  f"  /  crop x={crop[0]}, y={crop[1]}")
        draw.text((8, y+104), footer, fill=_FG)
    return result, board


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("before", type=Path)
    p.add_argument("after", type=Path)
    p.add_argument("output", type=Path, help="new PNG outside either input folder")
    p.add_argument("--region", required=True, nargs=4, type=int)
    p.add_argument("--frames", nargs=2, type=int)
    p.add_argument("--tolerance", type=int, default=0)
    p.add_argument("--limit", type=int, default=12)
    args = p.parse_args(argv)
    try:
        if (args.output.suffix.lower() != ".png" or
                any(args.output.resolve().is_relative_to(folder.resolve())
                    for folder in (args.before, args.after))):
            raise ValueError("choose a new PNG outside the input folders")
        result, board = review(args.before, args.after, args.region, allowed_frames=args.frames,
                               tolerance=args.tolerance, limit=args.limit)
        if board is not None:
            buffer = BytesIO()
            board.save(buffer, format="PNG")
            with args.output.open("xb") as out:
                out.write(buffer.getvalue())
    except (OSError, ValueError, Image.DecompressionBombError) as exc:
        p.error(str(exc))
    print(json.dumps(result))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
