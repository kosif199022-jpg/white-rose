"""Optional screen-space focus treatment for a single authored subject."""
from math import sqrt


def _number(value, name, low, high):
    if type(value) not in (int, float) or not low <= value <= high:
        raise ValueError(f"focus_light {name} must be between {low} and {high}")
    return float(value)


def _pair(value, name, low, high):
    if not isinstance(value, (tuple, list)) or len(value) != 2:
        raise ValueError(f"focus_light {name} requires two numbers")
    return [_number(component, name, low, high) for component in value]


def prepare(options, width, height):
    if not isinstance(options, dict) or options.keys() - {"center", "radii", "dim", "inner"}:
        raise ValueError("focus_light takes center, radii, dim and optional inner")
    x, y = _pair(options.get("center"), "center", 0, 1)
    rx, ry = _pair(options.get("radii"), "radii", .05, 1)
    dim = _number(options.get("dim"), "dim", 0, .85)
    inner = _number(options.get("inner", .45), "inner", 0, .9)
    report = {"space": "screen", "center": [x, y], "radii": [rx, ry],
              "inner": inner, "dim": dim}
    if dim == 0:
        return None, report
    from PIL import Image
    x2 = [(((i + .5) / width - x) / rx) ** 2 for i in range(width)]
    y2 = [(((i + .5) / height - y) / ry) ** 2 for i in range(height)]
    inner2 = inner ** 2
    mask = bytearray(width * height)
    for j, dy in enumerate(y2):
        for i, dx in enumerate(x2):
            distance2 = dx + dy
            if distance2 < 1:
                t = 1 if distance2 <= inner2 else (1 - sqrt(distance2)) / (1 - inner)
                smooth = t * t * (3 - 2 * t)
            else:
                smooth = 0
            mask[j * width + i] = round(255 * (1 - dim * (1 - smooth)))
    channel = Image.frombytes("L", (width, height), bytes(mask))
    return Image.merge("RGB", (channel,) * 3), report


def apply(pixels, width, height, mask):
    if mask is None:
        return pixels
    from PIL import Image, ImageChops
    image = Image.frombytes("RGB", (width, height), bytes(pixels))
    return ImageChops.multiply(image, mask).tobytes()
