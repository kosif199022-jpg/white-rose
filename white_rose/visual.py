"""White Rose's independent, bounded SVG and position interpolation primitives."""
from html import escape
from math import isfinite
import re

_COLOR = re.compile(r"(?:none|#[0-9a-fA-F]{3}|#[0-9a-fA-F]{6})", re.ASCII)


def _object(value, fields, name):
    if not isinstance(value, dict) or set(value) - fields:
        raise ValueError(f"invalid {name} object or unknown fields")
    return value


def _sequence(value, minimum, maximum, name):
    if not isinstance(value, list) or not minimum <= len(value) <= maximum:
        raise ValueError(f"{name} must be a list with {minimum}–{maximum} entries")
    return value


def _number(value, lower=-8192, upper=8192):
    if type(value) not in (float, int) or not lower <= value <= upper or not isfinite(value):
        raise ValueError(f"expected a finite number in [{lower}, {upper}]")
    return float(value)


def _n(value, lower=-8192, upper=8192):
    return format(_number(value, lower, upper), ".8g")


def _color(value):
    if not isinstance(value, str) or not _COLOR.fullmatch(value):
        raise ValueError("colors must be none, #RGB or #RRGGBB")
    return value


def render_svg(payload):
    """Render an SVG string from local geometric data only, never raw SVG."""
    _object(payload, {"width", "height", "background", "layers"}, "scene")
    w = _n(payload.get("width"), 1, 8192)
    h = _n(payload.get("height"), 1, 8192)
    layers = _sequence(payload.get("layers"), 0, 32, "layers")
    pieces = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">']
    if "background" in payload:
        color = _color(payload["background"])
        pieces.append(f'<rect width="{w}" height="{h}" fill="{color}"/>')
    count = nodes = 0
    geometry = {
        "line": {"x1", "y1", "x2", "y2"},
        "rect": {"x", "y", "width", "height"},
        "circle": {"cx", "cy", "r"},
        "ellipse": {"cx", "cy", "rx", "ry"},
        "polyline": {"points"},
        "polygon": {"points"},
    }
    for layer in layers:
        _object(layer, {"name", "opacity", "shapes"}, "layer")
        label = layer.get("name", "")
        if not isinstance(label, str) or len(label) > 160 or any(
            not (c in "\t\n\r" or 32 <= ord(c) <= 0xD7FF or 0xE000 <= ord(c) <= 0xFFFD
                 or 0x10000 <= ord(c) <= 0x10FFFF) for c in label
        ):
            raise ValueError("invalid layer name")
        shapes = _sequence(layer.get("shapes"), 0, 512, "shapes")
        count += len(shapes)
        if count > 2048:
            raise ValueError("scene exceeds shape budget")
        opacity = _n(layer.get("opacity", 1), 0, 1)
        pieces.append(f'<g opacity="{opacity}">')
        if label:
            pieces.append(f"<title>{escape(label)}</title>")
        for shape in shapes:
            if not isinstance(shape, dict) or not isinstance(shape.get("type"), str):
                raise ValueError("each shape needs a type")
            kind = shape["type"]
            if kind not in geometry:
                raise ValueError(f"unsupported shape: {kind}")
            keys = geometry[kind]
            _object(shape, {"type", "fill", "stroke", "stroke_width", "opacity"} | keys, "shape")
            if "points" in keys:
                points = _sequence(shape.get("points"), 3 if kind == "polygon" else 2, 256, "points")
                nodes += len(points)
                if nodes > 8192:
                    raise ValueError("scene exceeds point budget")
                coords = ["{0},{1}".format(*(_n(v) for v in _sequence(p, 2, 2, "point"))) for p in points]
                attrs = ['points="' + " ".join(coords) + '"']
            else:
                attrs = [f'{k}="{_n(shape.get(k), 0 if k in {"width", "height", "r", "rx", "ry"} else -8192)}"'
                         for k in sorted(keys)]
            line = kind in {"line", "polyline"}
            fill = _color(shape.get("fill", "none" if line else "#000"))
            stroke = _color(shape.get("stroke", "#000" if line else "none"))
            sw = _n(shape.get("stroke_width", 1), 0, 256)
            opacity = _n(shape.get("opacity", 1), 0, 1)
            attrs += [f'fill="{fill}"', f'stroke="{stroke}"', f'stroke-width="{sw}"', f'opacity="{opacity}"']
            pieces.append(f'<{kind} {" ".join(attrs)}/>')
        pieces.append("</g>")
    pieces.append("</svg>")
    return {"format": "svg", "svg": "\n".join(pieces), "shape_count": count, "layer_count": len(layers)}


def interpolate(payload):
    """Evaluate a 2D track at requested times, with deterministic easing."""
    _object(payload, {"keyframes", "sample_times", "easing"}, "track")
    keys = _sequence(payload.get("keyframes"), 2, 128, "keyframes")
    samples = _sequence(payload.get("sample_times"), 1, 512, "sample_times")
    easing = payload.get("easing", "linear")
    if easing not in ("linear", "smoothstep"):
        raise ValueError("easing must be linear or smoothstep")
    track = []
    for raw in keys:
        _object(raw, {"time", "x", "y"}, "keyframe")
        t = _number(raw.get("time"), 0, 3600)
        if track and t <= track[-1][0]:
            raise ValueError("keyframe times must be strictly increasing")
        track.append((t, _number(raw.get("x")), _number(raw.get("y"))))
    result = []
    for raw in samples:
        t = _number(raw, track[0][0], track[-1][0])
        for (t0,x0,y0),(t1,x1,y1) in zip(track, track[1:]):
            if t0 <= t <= t1:
                f = (t - t0) / (t1 - t0)
                if easing == "smoothstep":
                    f = f*f*(3-2*f)
                result.append({"time": t, "x": x0+f*(x1-x0), "y": y0+f*(y1-y0)})
                break
    return {"easing": easing, "samples": result}


HANDLERS = {"visual.svg": render_svg, "visual.interpolate": interpolate}
