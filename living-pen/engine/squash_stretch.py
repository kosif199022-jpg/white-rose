"""Squash & stretch with area preservation.

Implements the lesson's squash-and-stretch rules (rules 16-17): when a
form stretches in one direction it pinches in the other, and the total
volume -- in 2D, the area -- is preserved. The head ball itself deforms
first and the features are re-seated on the deformed ball, never the
other way round.

All functions are pure and deterministic. Rendering uses Pillow and
returns NumPy ``uint8`` RGB arrays, like ``anatomy.py``.
"""

from __future__ import annotations

import math

import numpy as np


def ellipse_area(a, b):
    """Area of an ellipse with semi-axes *a* and *b*."""
    return math.pi * float(a) * float(b)


def deform_axes(a, b, stretch):
    """Stretch an ellipse along its b-axis by *stretch*, keeping area.

    ``stretch > 1`` makes the form taller and narrower; ``stretch < 1``
    makes it wider and shorter. Because ``(a / s) * (b * s) == a * b``,
    the area is exactly preserved.
    """
    s = float(stretch)
    if s <= 0:
        raise ValueError("stretch must be positive")
    return float(a) / s, float(b) * s


def deform_point(x, y, centre, sx, sy):
    """Scale a point about *centre* by (sx, sy)."""
    cx, cy = float(centre[0]), float(centre[1])
    return (cx + (float(x) - cx) * float(sx),
            cy + (float(y) - cy) * float(sy))


def reseat_features(features, centre, sx, sy):
    """Re-seat named feature points on a deformed form.

    *features* maps a name to an (x, y) point; every point is scaled
    about *centre* by (sx, sy), exactly as the form itself deforms, so
    features stay glued to the surface they sit on.
    """
    return {name: deform_point(px, py, centre, sx, sy)
            for name, (px, py) in features.items()}


def head_ball(radius, stretch=1.0, tilt_deg=0.0):
    """A deformed head ball with its features re-seated on it.

    The neutral ball has radius *radius*. *stretch* deforms it with
    area preserved (see :func:`deform_axes`); *tilt_deg* rotates the
    feature layout around the ball centre. Features are placed in
    unit-ball coordinates (x right, y up, in units of the radius) and
    then scaled by the deformed semi-axes, so they sit on the deformed
    ball. Returns ``{"semi_axes": (a, b), "features": {...}}`` with
    feature positions in the same units, relative to the ball centre.
    """
    r = float(radius)
    a, b = deform_axes(r, r, stretch)
    unit = {
        "left_eye": (-0.35, 0.10),
        "right_eye": (0.35, 0.10),
        "nose": (0.0, -0.15),
        "mouth": (0.0, -0.45),
        "left_brow": (-0.35, 0.35),
        "right_brow": (0.35, 0.35),
    }
    theta = math.radians(float(tilt_deg))
    cos_t, sin_t = math.cos(theta), math.sin(theta)
    features = {}
    for name, (ux, uy) in unit.items():
        # Rotate in unit space, then scale by the deformed semi-axes.
        rx = ux * cos_t - uy * sin_t
        ry = ux * sin_t + uy * cos_t
        features[name] = (rx * a, ry * b)
    return {"semi_axes": (a, b), "features": features}


def check_area_preserved(a, b, stretch, tol=1e-9):
    """True when deforming (a, b) by *stretch* keeps the area."""
    before = ellipse_area(a, b)
    after = ellipse_area(*deform_axes(a, b, stretch))
    return abs(after - before) <= tol * max(1.0, before)


# --- Rendering -----------------------------------------------------------

def render_squash_stretch(width=660, height=240):
    """Three head balls: neutral, stretched tall, squashed wide.

    Each ball keeps the same area; the eyes, brows, nose and mouth are
    re-seated on the deformed ball. Returns a NumPy ``uint8`` RGB array.
    """
    from PIL import Image, ImageDraw

    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    ink = (30, 30, 30)
    skin = (245, 201, 155)
    red = (192, 57, 43)

    variants = [("neutral", 1.0), ("stretched tall", 1.25),
                ("squashed wide", 0.8)]
    panel_w = width // 3
    radius = 55.0
    for i, (label, stretch) in enumerate(variants):
        cx = panel_w * i + panel_w // 2
        cy = height // 2 + 5
        ball = head_ball(radius, stretch)
        a, b = ball["semi_axes"]
        draw.ellipse([cx - a, cy - b, cx + a, cy + b],
                     fill=skin, outline=ink, width=2)
        for name, (fx, fy) in ball["features"].items():
            px, py = cx + fx, cy - fy  # face space is y-up; image is y-down
            if "eye" in name:
                draw.ellipse([px - 4, py - 4, px + 4, py + 4], fill=ink)
            elif "brow" in name:
                draw.line([(px - 8, py), (px + 8, py)], fill=ink, width=2)
            elif name == "nose":
                draw.line([(px, py - 5), (px, py + 5)], fill=ink, width=2)
            elif name == "mouth":
                draw.arc([px - 12, py - 6, px + 12, py + 8],
                         start=0, end=180, fill=ink, width=2)
        # Force arrows: pull up / push down on the stretched ball.
        draw.line([(cx, cy - b - 8), (cx, cy - b - 26)], fill=red, width=2)
        draw.polygon([(cx - 5, cy - b - 22), (cx + 5, cy - b - 22),
                      (cx, cy - b - 32)], fill=red)
        draw.line([(cx, cy + b + 8), (cx, cy + b + 26)], fill=red, width=2)
        draw.polygon([(cx - 5, cy + b + 22), (cx + 5, cy + b + 22),
                      (cx, cy + b + 32)], fill=red)
        area = ellipse_area(a, b)
        draw.text((panel_w * i + 8, 8), f"{label}  area={area:.0f}",
                  fill=ink)
    return np.asarray(img)
