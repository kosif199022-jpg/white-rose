"""Seven-step character build and expression forces.

Implements the lesson's character workflow (rules 1, 2, 6, 8, 13-17, 28)
as deterministic code:

- Seven steps, in order: story -> action line -> big shapes -> small
  shapes -> details -> silhouette check -> one telling prop. Big shapes
  come before small shapes, details come last; the build refuses to run
  out of order.
- Expressions are forces before features: each expression is a set of
  push / pull vectors (mirror the face, feel the force, then draw).
  Applying the forces moves the features; the head ball itself is
  deformed first, with the features re-seated on it (see
  ``squash_stretch.head_ball``).

Feature coordinates are in face space: x right, y up, in units of the
head-ball radius, relative to the ball centre. Rendering uses Pillow
and returns NumPy ``uint8`` RGB arrays, like ``anatomy.py``.
"""

from __future__ import annotations

import math

import numpy as np

from squash_stretch import head_ball


BUILD_STEPS = (
    ("story", "one-sentence story first"),
    ("action_line", "single flowing action line"),
    ("big_shapes", "big masses: head ball, torso, tail"),
    ("small_shapes", "smaller shapes inside: jaw, belly, paws"),
    ("details", "details last: eyes, teeth, markings"),
    ("silhouette", "silhouette check in black"),
    ("signature", "one telling prop"),
)

_STEP_KEYS = [key for key, _ in BUILD_STEPS]


def build_steps():
    """The seven build steps, in order, as a list of dicts."""
    return [{"index": i, "key": key, "name": name}
            for i, (key, name) in enumerate(BUILD_STEPS)]


def steps_in_order(done_keys):
    """True when the completed steps run in build order, no skipping back.

    A step may only be marked done after every earlier step is done:
    ``done_keys`` must be a prefix of the build order.
    """
    done = list(done_keys)
    if len(set(done)) != len(done):
        return False
    return done == _STEP_KEYS[:len(done)]


def next_step(done_keys):
    """The next build step after the completed ones, or None when done."""
    if not steps_in_order(done_keys):
        raise ValueError("completed steps are out of order")
    if len(done_keys) == len(_STEP_KEYS):
        return None
    return build_steps()[len(done_keys)]


# --- Expression forces ---------------------------------------------------

# Each expression maps feature names to (dx, dy, kind): a push/pull vector
# in face space (x right, y up), in units of the head-ball radius.
# Mirror the expression first, feel where the face pulls and pushes,
# then draw -- the vectors are the forces, the features follow them.
EXPRESSION_FORCES = {
    "joy": {
        "left_cheek": (0.0, 0.30, "push"),
        "right_cheek": (0.0, 0.30, "push"),
        "mouth_left": (-0.25, 0.20, "pull"),
        "mouth_right": (0.25, 0.20, "pull"),
        "left_eye": (0.0, -0.10, "push"),
        "right_eye": (0.0, -0.10, "push"),
    },
    "anger": {
        "left_brow": (0.20, -0.25, "pull"),
        "right_brow": (-0.20, -0.25, "pull"),
        "jaw": (0.0, -0.20, "push"),
        "mouth": (0.0, -0.15, "pull"),
    },
    "surprise": {
        "jaw": (0.0, -0.40, "pull"),
        "left_brow": (0.0, 0.30, "push"),
        "right_brow": (0.0, 0.30, "push"),
        "mouth": (0.0, -0.20, "pull"),
    },
    "sadness": {
        "left_brow": (0.10, 0.30, "pull"),
        "right_brow": (-0.10, 0.30, "pull"),
        "mouth_left": (0.15, -0.25, "pull"),
        "mouth_right": (-0.15, -0.25, "pull"),
    },
    "focus": {
        "left_brow": (0.15, -0.15, "pull"),
        "right_brow": (-0.15, -0.15, "pull"),
        "mouth": (0.0, -0.05, "pull"),
    },
}


def expression_forces(expression):
    """The push/pull force vectors for an expression (a copy)."""
    if expression not in EXPRESSION_FORCES:
        raise ValueError(f"unknown expression: {expression!r}")
    return {name: tuple(vec)
            for name, vec in EXPRESSION_FORCES[expression].items()}


def apply_forces(features, forces, strength=1.0):
    """Move feature points by their force vectors, scaled by *strength*.

    *features* maps a name to an (x, y) point; *forces* maps a name to
    (dx, dy, kind). Features with no force stay where they are. Returns
    a new dict; the input is untouched.
    """
    moved = dict(features)
    for name, (dx, dy, _kind) in forces.items():
        if name in moved:
            x, y = moved[name]
            moved[name] = (x + dx * float(strength),
                           y + dy * float(strength))
    return moved


def mirror_features(features, axis_x=0.0):
    """Mirror feature points across a vertical axis -- the mirror check.

    Mirroring the face shows whether an expression reads from both
    sides; a lopsided expression fails the mirror.
    """
    return {name: (2.0 * float(axis_x) - x, y)
            for name, (x, y) in features.items()}


# --- Rendering -----------------------------------------------------------

def render_character_build(expression="joy", stretch=1.0, width=500,
                           height=500):
    """A character head built by the seven steps, wearing an expression.

    The head ball is deformed first (squash & stretch, area preserved),
    the features are re-seated on it, and the expression's force arrows
    are drawn over the face. Returns a NumPy ``uint8`` RGB array.
    """
    from PIL import Image, ImageDraw

    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    ink = (30, 30, 30)
    skin = (245, 201, 155)
    red = (192, 57, 43)

    cx, cy = width // 2, height // 2 - 20
    radius = 110.0
    ball = head_ball(radius, stretch)
    a, b = ball["semi_axes"]
    draw.ellipse([cx - a, cy - b, cx + a, cy + b],
                 fill=skin, outline=ink, width=3)
    # Body mass under the head (big shapes before details).
    draw.ellipse([cx - 90, cy + b - 30, cx + 90, height - 20],
                 fill=(230, 126, 34), outline=ink, width=2)

    features = dict(ball["features"])
    # Cheeks and jaw are derived from the ball's own geometry.
    features["left_cheek"] = (-0.45 * a, -0.25 * b)
    features["right_cheek"] = (0.45 * a, -0.25 * b)
    features["jaw"] = (0.0, -0.85 * b)
    features["mouth_left"] = (-0.25 * a, -0.45 * b)
    features["mouth_right"] = (0.25 * a, -0.45 * b)

    forces = expression_forces(expression)
    moved = apply_forces(features, forces, strength=0.6)

    def to_px(pt):
        return (cx + pt[0], cy - pt[1])  # face space is y-up

    # Force arrows first (forces before features), then the features.
    for name, (dx, dy, kind) in forces.items():
        if name not in features:
            continue
        start = to_px(features[name])
        end = to_px((features[name][0] + dx * 0.6 * radius * 0.5,
                     features[name][1] + dy * 0.6 * radius * 0.5))
        draw.line([start, end], fill=red, width=2)
        angle = math.atan2(end[1] - start[1], end[0] - start[0])
        tip = end
        for da in (2.6, -2.6):
            wing = (tip[0] - 10 * math.cos(angle + da),
                    tip[1] - 10 * math.sin(angle + da))
            draw.line([tip, wing], fill=red, width=2)
        draw.text((end[0] + 4, end[1] - 6), kind, fill=red)

    for name, pt in moved.items():
        px, py = to_px(pt)
        if "eye" in name:
            draw.ellipse([px - 7, py - 7, px + 7, py + 7], fill=ink)
        elif "brow" in name:
            draw.line([(px - 14, py), (px + 14, py)], fill=ink, width=3)
        elif "cheek" in name:
            draw.ellipse([px - 5, py - 5, px + 5, py + 5],
                         outline=red, width=1)
        elif name in ("mouth", "mouth_left", "mouth_right"):
            draw.ellipse([px - 4, py - 4, px + 4, py + 4], fill=ink)
        elif name == "jaw":
            draw.line([(cx - 30, py), (cx + 30, py)], fill=ink, width=2)
        elif name == "nose":
            draw.line([(px, py - 6), (px, py + 6)], fill=ink, width=2)
    draw.text((10, 10), f"expression: {expression}  stretch: {stretch}",
              fill=ink)
    return np.asarray(img)
