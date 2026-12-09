"""Feathered edge shading around an authored ellipse in final image coordinates."""
import math

from .visual import _number


def _pair(spec, key, least, most):
    values = spec[key]
    if not isinstance(values, list) or len(values) != 2:
        raise ValueError(f"{key} needs two numbers")
    return [_number(v, least, most) for v in values]


def prepare(spec, width, height):
    if not isinstance(spec, dict) or set(spec) != {"center", "clear_radius", "strength", "feather"}:
        raise ValueError("edge_vignette needs center, clear_radius, strength and feather")
    try:
        center = _pair(spec, "center", 0, 1)
        radius = _pair(spec, "clear_radius", .03, .9)
        strength = _number(spec["strength"], 0, .9)
        feather = _number(spec["feather"], .1, 5)
    except ValueError as exc:
        raise ValueError(f"edge_vignette: {exc}") from exc
    proof = dict(center=center, clear_radius=radius, strength=strength,
                 feather=feather, stage="before_iris_after_camera")
    if not strength:
        return None, proof
    try:
        from PIL import Image, ImageChops
    except ImportError as exc:
        raise ValueError("edge_vignette requires Pillow") from exc
    xs = [((x / (width - 1) - center[0]) / radius[0]) ** 2 for x in range(width)]
    ys = [((y / (height - 1) - center[1]) / radius[1]) ** 2 for y in range(height)]
    gains = bytearray()
    for y in ys:
        for x in xs:
            t = min(1, max(0, (math.sqrt(x+y) - 1) / feather))
            gains.append(round(255 * (1 - strength * t*t*(3 - 2*t))))
    gain = Image.frombytes("L", (width, height), bytes(gains)).convert("RGB")
    return (Image, ImageChops, gain), proof


def apply(pixels, width, height, prepared):
    effect, _ = prepared
    if effect is None:
        return pixels
    image, chops, gain = effect
    return chops.multiply(image.frombytes("RGB", (width, height), bytes(pixels)), gain).tobytes()
