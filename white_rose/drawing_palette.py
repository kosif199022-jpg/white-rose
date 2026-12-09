"""Resolve named ink and fill colors without changing drawn geometry."""
import re

_NAME = re.compile(r"[a-z][a-z0-9_-]{0,31}")
_HEX = re.compile(r"#[0-9a-fA-F]{6}")


def read_palette(value):
    if not isinstance(value, dict) or len(value) > 64:
        raise ValueError("drawing_palette must be an object with at most 64 swatches")
    for name, color in value.items():
        if (not isinstance(name, str) or not _NAME.fullmatch(name)
                or not isinstance(color, str) or not _HEX.fullmatch(color)):
            raise ValueError("drawing_palette needs lower-case swatch names and #RRGGBB colors")
    return {name: color.lower() for name, color in value.items()}


def stroke_color(stroke, palette, used):
    if "swatch" not in stroke:
        return stroke.get("color", "#2c2434")
    name = stroke["swatch"]
    if "color" in stroke or not isinstance(name, str) or name not in palette:
        raise ValueError("stroke swatch must name a defined color and cannot be combined with color")
    color = palette[name]
    if used is not None:
        used[name] = color
    return color
