"""Figure construction procedures, as geometry.

Implements the construction rules the drawing lessons teach, as pure
functions over measurements — no book text is reproduced, only the
proportions themselves:

- Loomis head: the cranium is a ball, the jaw is the bottom third; the
  head divides in thirds (hairline, brow, nose base, chin) and the eye
  line sits at the exact middle of the head. Face width is five eye-widths.
- The equilateral-triangle self-check: outside corners of the eyes to the
  base of the lower lip must be equal distances.
- The 8-head figure: body height is eight head units; chin 1, nipples 2,
  navel 3, crotch 4, mid-thigh 5, knees 6, calves 7, feet 8.

All coordinates are in the same units as the inputs (pixels, mm, whatever
the caller uses). :func:`render_head_construction` draws the construction
as a diagram with Pillow and returns a NumPy array.
"""

from __future__ import annotations

import math

# --- Head ---------------------------------------------------------------

# Fractions of head height, measured from the top of the head.
HEAD_TOP = 0.0
HAIRLINE_Y = 0.0        # top of the head is the hairline in construction
BROW_Y = 1.0 / 3.0      # brow line: first third
NOSE_BASE_Y = 2.0 / 3.0  # nose base: second third
CHIN_Y = 1.0            # chin: bottom of the head
EYE_LINE_Y = 0.5        # eye line: exact middle of the head
CRANIUM_FRACTION = 2.0 / 3.0  # the ball is the top two thirds
JAW_FRACTION = 1.0 / 3.0      # the jaw is the bottom third

FACE_WIDTH_EYES = 5.0       # face width in eye-widths
NOSE_TIP_BELOW_EYE_EYES = 1.5   # nose tip below the eye line
MOUTH_BELOW_NOSE_EYES = 0.5     # mouth below the nose tip
FEMALE_MOUTH_WIDTH_EYES = 0.5


def head_landmarks(head_height, head_width=None):
    """Landmark y-coordinates (from the top of the head) for a head.

    Returns a dict of named fractions/positions in the caller's units.
    When *head_width* is given, eye-width geometry is included too.
    """
    h = float(head_height)
    landmarks = {
        "head_height": h,
        "hairline_y": h * HAIRLINE_Y,
        "brow_y": h * BROW_Y,
        "eye_line_y": h * EYE_LINE_Y,
        "nose_base_y": h * NOSE_BASE_Y,
        "chin_y": h * CHIN_Y,
        "cranium_height": h * CRANIUM_FRACTION,
        "jaw_height": h * JAW_FRACTION,
    }
    if head_width is not None:
        w = float(head_width)
        eye = w / FACE_WIDTH_EYES
        landmarks.update({
            "head_width": w,
            "eye_width": eye,
            "nose_tip_y": h * EYE_LINE_Y + eye * NOSE_TIP_BELOW_EYE_EYES,
            "mouth_y": (h * EYE_LINE_Y
                        + eye * (NOSE_TIP_BELOW_EYE_EYES
                                 + MOUTH_BELOW_NOSE_EYES)),
            "ear_top_y": h * EYE_LINE_Y,
            "ear_bottom_y": h * NOSE_BASE_Y,
            "female_mouth_width": eye * FEMALE_MOUTH_WIDTH_EYES,
        })
    return landmarks


def figure_landmarks(body_height):
    """Landmark y-coordinates for an 8-head figure.

    One head unit is body_height / 8. Returns a dict of named heights
    measured from the top of the head.
    """
    unit = float(body_height) / 8.0
    return {
        "head_unit": unit,
        "body_height": float(body_height),
        "chin_y": unit * 1,
        "nipples_y": unit * 2,
        "navel_y": unit * 3,
        "crotch_y": unit * 4,
        "mid_thigh_y": unit * 5,
        "knees_y": unit * 6,
        "calves_y": unit * 7,
        "feet_y": unit * 8,
    }


def triangle_check(eye_left, eye_right, lip_base):
    """Equilateral-triangle self-check for a face.

    *eye_left*, *eye_right*, *lip_base* are (x, y) points: the outside
    corners of the eyes and the base of the lower lip. Returns a dict with
    the three side lengths and the worst relative deviation from equal.
    A well-placed face has all three sides equal.
    """
    def dist(p, q):
        return math.hypot(p[0] - q[0], p[1] - q[1])

    a = dist(eye_left, eye_right)   # across the eyes
    b = dist(eye_left, lip_base)    # left eye to lip
    c = dist(eye_right, lip_base)   # right eye to lip
    mean = (a + b + c) / 3.0
    worst = max(abs(a - mean), abs(b - mean), abs(c - mean))
    return {
        "side_eyes": a,
        "side_left_lip": b,
        "side_right_lip": c,
        "mean": mean,
        "worst_deviation": worst,
        "relative_deviation": (worst / mean) if mean else 0.0,
    }


def is_well_placed(eye_left, eye_right, lip_base, tolerance=0.05):
    """True when the face triangle is equilateral within *tolerance*."""
    return triangle_check(eye_left, eye_right, lip_base)[
        "relative_deviation"] <= tolerance


# --- Rendering ---------------------------------------------------------------

def render_head_construction(width=400, height=600):
    """Draw the Loomis head construction as a diagram.

    Returns a NumPy ``uint8`` RGB array: white background, the cranium ball,
    the thirds (hairline / brow / nose base / chin), the eye line, and the
    equilateral face triangle. Requires numpy and Pillow (both in
    requirements.txt).
    """
    import numpy as np
    from PIL import Image, ImageDraw

    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    ink = (30, 30, 30)
    guide = (180, 60, 60)

    # Head box: width 5 eye-widths, height = width * 1.25 (typical head).
    head_h = int(height * 0.8)
    head_w = int(head_h * 0.75)
    x0 = (width - head_w) // 2
    y0 = (height - head_h) // 2
    x1, y1 = x0 + head_w, y0 + head_h

    # Cranium ball: top two thirds.
    ball_h = int(head_h * CRANIUM_FRACTION)
    draw.ellipse([x0, y0, x1, y0 + ball_h], outline=ink, width=3)
    # Jaw: bottom third, narrowed.
    jaw_inset = head_w // 6
    draw.line([(x0, y0 + ball_h), (x0 + jaw_inset, y1)], fill=ink, width=3)
    draw.line([(x1, y0 + ball_h), (x1 - jaw_inset, y1)], fill=ink, width=3)
    draw.line([(x0 + jaw_inset, y1), (x1 - jaw_inset, y1)], fill=ink, width=3)

    # Thirds + eye line.
    for frac, label in ((BROW_Y, "brow"), (NOSE_BASE_Y, "nose"),
                        (EYE_LINE_Y, "eyes")):
        y = y0 + int(head_h * frac)
        draw.line([(x0 - 12, y), (x1 + 12, y)], fill=guide, width=2)

    # Equilateral face triangle: outside eye corners to lip base.
    eye = head_w / FACE_WIDTH_EYES
    left_eye = (x0 + int(eye), y0 + int(head_h * EYE_LINE_Y))
    right_eye = (x1 - int(eye), y0 + int(head_h * EYE_LINE_Y))
    lip = ((left_eye[0] + right_eye[0]) // 2,
           y0 + int(head_h * EYE_LINE_Y)
           + int(eye * (NOSE_TIP_BELOW_EYE_EYES + MOUTH_BELOW_NOSE_EYES)))
    draw.line([left_eye, right_eye], fill=guide, width=2)
    draw.line([left_eye, lip], fill=guide, width=2)
    draw.line([right_eye, lip], fill=guide, width=2)
    return np.asarray(img)
