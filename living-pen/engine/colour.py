"""Dual colour scheme, area balance and thirds composition.

Implements the lesson's colour and composition rules (rules 24, 37-38)
as deterministic code:

- Dual scheme: two base hues plus the complement of each -- the
  complement sits exactly 180 degrees away on the colour wheel, which
  is arithmetic, not taste.
- Colour shapes are balanced big / medium / small, and the eye is led
  along one flowing path from the biggest shape to the smallest.
- Rule of thirds: the frame divides at exactly 1/3 and 2/3, and the
  important elements sit on the intersections.

All functions are pure and deterministic. Rendering uses Pillow and
returns NumPy ``uint8`` RGB arrays, like ``anatomy.py``.
"""

from __future__ import annotations

import colorsys
import math

import numpy as np


# --- Dual colour scheme --------------------------------------------------

def complement(hue):
    """The complement of a hue: exactly 180 degrees around the wheel."""
    return (float(hue) + 180.0) % 360.0


def dual_scheme(hue_a, hue_b):
    """Two base hues and their complements -- four colours for a scene."""
    return {
        "base_a": float(hue_a) % 360.0,
        "complement_a": complement(hue_a),
        "base_b": float(hue_b) % 360.0,
        "complement_b": complement(hue_b),
    }


def hue_to_rgb(hue, saturation=0.75, value=0.85):
    """A hue (degrees) to an (r, g, b) tuple of ints in [0, 255]."""
    r, g, b = colorsys.hsv_to_rgb((float(hue) % 360.0) / 360.0,
                                  float(saturation), float(value))
    return (int(round(r * 255)), int(round(g * 255)), int(round(b * 255)))


def check_complements(scheme, tol=1e-9):
    """True when each complement sits exactly 180 degrees from its base."""
    return (abs((scheme["complement_a"] - scheme["base_a"]) % 360.0 - 180.0)
            <= tol
            and abs((scheme["complement_b"] - scheme["base_b"]) % 360.0
                    - 180.0) <= tol)


# --- Area balance and eye path -------------------------------------------

def area_balance(areas):
    """Big / medium / small balance of three colour-shape areas.

    Returns the areas sorted largest first, the step ratios, and whether
    the balance holds: each step down must be a real step (at least
    1.2x) and the biggest must not swallow the smallest (at most 8x).
    """
    ordered = sorted((float(a) for a in areas), reverse=True)
    big, medium, small = ordered[0], ordered[1], ordered[2]
    ratio_big_medium = big / medium if medium else float("inf")
    ratio_medium_small = medium / small if small else float("inf")
    balanced = (1.2 <= ratio_big_medium <= 8.0
                and 1.2 <= ratio_medium_small <= 8.0)
    return {
        "ordered": ordered,
        "ratio_big_medium": ratio_big_medium,
        "ratio_medium_small": ratio_medium_small,
        "balanced": balanced,
    }


def eye_path(shapes):
    """The eye's path through a composition: big -> medium -> small.

    *shapes* is a list of dicts with ``name``, ``area`` and ``x``, ``y``
    (the shape's centre). The path visits the shapes in decreasing area
    order -- the eye is led, never left to wander. Returns the visit
    order, the path length, and whether the path starts at the biggest
    shape.
    """
    ordered = sorted(shapes, key=lambda s: float(s["area"]), reverse=True)
    order = [s["name"] for s in ordered]
    length = 0.0
    for a, b in zip(ordered, ordered[1:]):
        length += math.hypot(float(b["x"]) - float(a["x"]),
                             float(b["y"]) - float(a["y"]))
    return {
        "order": order,
        "length": length,
        "starts_big": bool(ordered) and ordered[0]["name"] == order[0],
        "points": [(float(s["x"]), float(s["y"])) for s in ordered],
    }


# --- Rule of thirds ------------------------------------------------------

def thirds_lines(width, height):
    """The thirds grid: lines at exactly 1/3 and 2/3 of the frame."""
    w, h = float(width), float(height)
    return ([w / 3.0, 2.0 * w / 3.0], [h / 3.0, 2.0 * h / 3.0])


def thirds_intersections(width, height):
    """The four points where the thirds lines cross."""
    xs, ys = thirds_lines(width, height)
    return [(x, y) for x in xs for y in ys]


# --- Rendering -----------------------------------------------------------

def render_dual_scheme(width=600, height=300, hue_a=265.0, hue_b=35.0):
    """Colour wheel with the four dual-scheme hues marked, plus swatches.

    Returns a NumPy ``uint8`` RGB array.
    """
    from PIL import Image, ImageDraw

    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    ink = (30, 30, 30)
    scheme = dual_scheme(hue_a, hue_b)

    # Wheel: 360 one-degree sectors around the left half.
    cx, cy, r = width // 4, height // 2, 110
    for deg in range(360):
        draw.pieslice([cx - r, cy - r, cx + r, cy + r],
                      start=deg, end=deg + 1,
                      fill=hue_to_rgb(deg, 0.9, 0.9))
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=ink, width=2)
    labels = [("base A", scheme["base_a"]), ("comp A", scheme["complement_a"]),
              ("base B", scheme["base_b"]), ("comp B", scheme["complement_b"])]
    for name, hue in labels:
        a = math.radians(hue)
        px, py = cx + r * math.cos(a), cy - r * math.sin(a)
        draw.ellipse([px - 6, py - 6, px + 6, py + 6], fill=ink)
        draw.text((px + 8, py - 6), f"{name} {hue:.0f}°", fill=ink)

    # Swatches on the right half.
    x0 = width // 2 + 20
    for i, (name, hue) in enumerate(labels):
        y0 = 30 + i * 60
        draw.rectangle([x0, y0, x0 + 60, y0 + 40],
                       fill=hue_to_rgb(hue), outline=ink, width=2)
        draw.text((x0 + 70, y0 + 12), f"{name} — {hue:.0f}°", fill=ink)
    return np.asarray(img)


def render_composition(width=600, height=360):
    """Thirds grid, big / medium / small shapes, and the eye path.

    Returns a NumPy ``uint8`` RGB array.
    """
    from PIL import Image, ImageDraw

    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    ink = (30, 30, 30)
    grey = (170, 170, 170)
    red = (192, 57, 43)

    xs, ys = thirds_lines(width, height)
    for x in xs:
        draw.line([(x, 0), (x, height)], fill=grey, width=1)
    for y in ys:
        draw.line([(0, y), (width, y)], fill=grey, width=1)

    shapes = [
        {"name": "big", "area": 3.4 * 2.2,
         "x": 2.0, "y": 1.4},
        {"name": "medium", "area": 1.1 * 1.5,
         "x": 6.1, "y": 1.8},
        {"name": "small", "area": math.pi * 0.55 * 0.45,
         "x": 8.6, "y": 4.9},
    ]
    # Map the 10x6 composition space onto the canvas.
    def map_pt(px, py):
        return (px / 10.0 * width, height - py / 6.0 * height)

    bx, by = map_pt(0.3, 0.3)
    draw.rectangle([bx, map_pt(0.3, 2.5)[1], map_pt(3.7, 0.3)[0], by],
                   fill=(125, 60, 152), outline=ink, width=2)
    draw.text(map_pt(1.6, 1.4), "BIG", fill="white")
    mx, my = map_pt(5.0, 0.6)
    draw.polygon([map_pt(5.0, 0.6), map_pt(7.2, 0.6), map_pt(6.1, 3.6)],
                 fill=(230, 126, 34), outline=ink)
    draw.text(map_pt(5.7, 1.3), "MEDIUM", fill=ink)
    sx, sy = map_pt(8.6, 4.9)
    draw.ellipse([sx - 33, sy - 27, sx + 33, sy + 27],
                 fill=(46, 134, 193), outline=ink, width=2)
    draw.text((sx - 14, sy - 7), "small", fill="white")

    path = eye_path(shapes)
    pts = [map_pt(x, y) for x, y in path["points"]]
    draw.line(pts, fill=red, width=2)
    for pt in pts:
        draw.ellipse([pt[0] - 5, pt[1] - 5, pt[0] + 5, pt[1] + 5],
                     fill=red)
    return np.asarray(img)


# --- Day-night palette (2026-12-06, model from line-art-animation study) --
# Own stops/values: a palette keyed by hour of day, linearly interpolated
# (circular over 24 h) so a scene can run dawn -> noon -> dusk -> night
# as a pure function of time. Shadow colour is picked from the same clock.

DAY_NIGHT_STOPS = (
    # hour, sky, shadow, light
    (0.0, (18, 24, 48), (10, 12, 28), (255, 214, 140)),
    (6.0, (250, 183, 140), (96, 84, 110), (255, 226, 170)),
    (8.0, (170, 210, 235), (110, 130, 155), (255, 244, 214)),
    (12.0, (135, 195, 240), (100, 125, 150), (255, 250, 230)),
    (17.0, (245, 190, 130), (105, 90, 110), (255, 220, 160)),
    (19.0, (120, 95, 140), (55, 50, 85), (255, 200, 130)),
    (21.0, (30, 36, 68), (16, 20, 42), (255, 214, 140)),
)


def _lerp_rgb(a, b, f):
    return tuple(int(round(a[i] + (b[i] - a[i]) * f)) for i in range(3))


def day_night_palette(hour):
    """Sky/shadow/light RGB at ``hour`` (0-24, wraps), pure and exact at stops."""
    h = float(hour) % 24.0
    stops = DAY_NIGHT_STOPS
    for i, stop in enumerate(stops):
        nxt = stops[(i + 1) % len(stops)]
        start, end = stop[0], nxt[0] if i + 1 < len(stops) else nxt[0] + 24.0
        hh = h if h >= start else h + 24.0
        if start <= hh <= end:
            f = 0.0 if end == start else (hh - start) / (end - start)
            return {"hour": h,
                    "sky": _lerp_rgb(stop[1], nxt[1], f),
                    "shadow": _lerp_rgb(stop[2], nxt[2], f),
                    "light": _lerp_rgb(stop[3], nxt[3], f)}
    raise AssertionError("unreachable: stops cover 24 h")
