"""Bounded, local appearance operations on explicitly supplied samples."""
from math import sqrt


def _integer(x, low, high, label):
    if type(x) is not int or not low <= x <= high:
        raise ValueError(f"{label} must be an integer from {low} to {high}")
    return x


def _grid(grid):
    if not isinstance(grid, list) or not 1 <= len(grid) <= 256:
        raise ValueError("expected an RGB grid, 1–256 rows")
    width = None
    out = []
    for row in grid:
        if not isinstance(row, list) or not 1 <= len(row) <= 256:
            raise ValueError("expected 1–256 pixels per row")
        if width is None:
            width = len(row)
            if width * len(grid) > 16_384:
                raise ValueError("maximum 16,384 pixels")
        elif len(row) != width:
            raise ValueError("pixels must form a rectangular grid")
        for px in row:
            if not isinstance(px, list) or len(px) != 3:
                raise ValueError("an RGB pixel must be [r,g,b]")
            out.append(tuple(_integer(c, 0, 255, "RGB channel") for c in px))
    return width, len(grid), out


def palette(payload):
    width, height, pixels = _grid(payload.get("pixels"))
    count = _integer(payload.get("max_colors", 8), 1, 32, "max_colors")
    width_bin = _integer(payload.get("bin_width", 24), 1, 128, "bin_width")
    bins = {}
    for pixel in pixels:
        key = tuple(c // width_bin for c in pixel)
        b = bins.get(key)
        if b is None:
            bins[key] = [1, *pixel]
        else:
            b[0] += 1
            for j in range(3):
                b[j + 1] += pixel[j]
    groups = sorted(bins.items(), key=lambda x: (-x[1][0], x[0]))[:count]
    return {"type": "color_palette", "width": width, "height": height,
            "sample_count": len(pixels), "bin_width": width_bin,
            "colors": [{"rgb": [round(c / n) for c in totals], "count": n,
                        "fraction": round(n / len(pixels), 6)}
                       for _, (n, *totals) in groups]}


def _summaries(pixels):
    means = [sum(px[c] for px in pixels) / len(pixels) for c in range(3)]
    sigma = [sqrt(sum((px[c]-means[c]) ** 2 for px in pixels) / len(pixels))
             for c in range(3)]
    return means, sigma


def transfer(payload):
    width, height, src = _grid(payload.get("source"))
    _, _, ref = _grid(payload.get("reference"))
    strength = payload.get("strength", 1)
    if type(strength) not in (float, int) or not 0 <= strength <= 1:
        raise ValueError("strength must be a number from 0 to 1")
    before, spread = _summaries(src)
    target, target_spread = _summaries(ref)
    gains = [max(.25, min(4, t/s)) if s > 1e-9 else 1
             for s, t in zip(spread, target_spread)]
    mapped = []
    clipped = 0
    for px in src:
        row = []
        for c in range(3):
            target_value = target[c] + gains[c] * (px[c] - before[c])
            mix = px[c] + strength * (target_value - px[c])
            clipped += int(not 0 <= mix <= 255)
            row.append(max(0, min(255, round(mix))))
        mapped.append(row)
    after, _ = _summaries(mapped)
    return {"type": "color_transfer", "width": width, "height": height,
            "pixels": [mapped[i:i + width] for i in range(0, len(src), width)],
            "source_mean": [round(x, 3) for x in before],
            "reference_mean": [round(x, 3) for x in target],
            "result_mean": [round(x, 3) for x in after],
            "clipped_channels": clipped,
            "method": "bounded RGB mean/spread matching; no spatial registration or exact reproduction"}


def _mask(rows):
    if not isinstance(rows, list) or not 1 <= len(rows) <= 96:
        raise ValueError("mask requires 1–96 binary row strings")
    width = None
    coords = set()
    for y, r in enumerate(rows):
        if not isinstance(r, str) or not 1 <= len(r) <= 96 or set(r) - {"0", "1"}:
            raise ValueError("mask rows use 1–96 characters of 0/1")
        if width is None:
            width = len(r)
        elif len(r) != width:
            raise ValueError("mask rows must have equal lengths")
        coords.update((x, y) for x, v in enumerate(r) if v == "1")
    if not coords:
        raise ValueError("foreground mask cannot be empty")
    return (width, len(rows)), coords


def _alignment(a, b, max_shift):
    # Count coincident foreground pixels for each translation. Moving
    # pixels beyond the canvas never erases them from the union.
    na, nb = len(a), len(b)
    shifts = [(dx, dy) for dy in range(-max_shift, max_shift + 1)
              for dx in range(-max_shift, max_shift + 1)]
    best = None
    for dx, dy in shifts:
        overlap = sum((x + dx, y + dy) in a for x, y in b)
        key = (-overlap, abs(dx) + abs(dy), dy, dx)
        if best is None or key < best:
            best = key
    neg, _, dy, dx = best
    overlap = -neg
    union = na + nb - overlap
    return {"iou": overlap / union, "dx": dx, "dy": dy,
            "intersection": overlap, "union": union,
            "provenance": "IoU of caller-supplied binary masks; shifts move candidate"}


def mask_align(payload):
    ashape, a = _mask(payload.get("reference"))
    bshape, b = _mask(payload.get("candidate"))
    if ashape != bshape:
        raise ValueError("normalize both masks to the same canvas before comparing")
    shift = _integer(payload.get("max_shift", 3), 0, 6, "max_shift")
    return {"type": "mask_alignment", **_alignment(a, b, shift)}


def rank_masks(payload):
    ashape, a = _mask(payload.get("reference"))
    rows = payload.get("candidates")
    if not isinstance(rows, list) or not 1 <= len(rows) <= 24:
        raise ValueError("supply 1–24 named candidate masks")
    shift = _integer(payload.get("max_shift", 2), 0, 4, "max_shift")
    out, seen = [], set()
    operations = 0
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("candidate must contain id and mask")
        name = row.get("id")
        if not isinstance(name, str) or not 1 <= len(name) <= 96 or name in seen:
            raise ValueError("candidate ids must be unique strings of 1–96 characters")
        seen.add(name)
        bshape, b = _mask(row.get("mask"))
        if ashape != bshape:
            raise ValueError("normalize candidate masks to the reference canvas")
        operations += (2 * shift + 1)**2 * len(b)
        if operations > 5_000_000:
            raise ValueError("too many mask comparisons; reduce candidates or max_shift")
        out.append({"id": name, **_alignment(a, b, shift)})
    out.sort(key=lambda r: (-r["iou"], abs(r["dx"])+abs(r["dy"]), r["id"]))
    return {"type": "appearance_candidate_rank", "ranking": out,
            "limits": "ranks supplied raster masks only; does not identify or rasterize a font"}


HANDLERS = {"look.palette": palette, "look.color_transfer": transfer,
            "look.mask_align": mask_align, "look.rank_masks": rank_masks}
INFO = {
    "look.palette": ("استخراج لوحة ألوان بتجميع عينات RGB", "pixels[][][], max_colors?, bin_width?"),
    "look.color_transfer": ("مطابقة تقريبية لمتوسط وتباين الألوان من عينات مرجعية", "source[][][], reference[][][], strength?"),
    "look.mask_align": ("قياس تداخل قناعين بعد إزاحة محدودة", "reference[], candidate[], max_shift?"),
    "look.rank_masks": ("ترتيب أقنعة مرشحة حسب التطابق مع المرجع", "reference[], candidates[{id,mask}], max_shift?"),
}
