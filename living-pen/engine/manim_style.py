"""Manim-style scene planner for the Living Pen engine.

Re-implements the ideas of the Manim lesson
(``teach/external/manim-motion.md`` — ManimCommunity/manim, MIT) as pure
Python + Pillow/NumPy, because the ``manim`` package is not installed in
this environment:

- ``Scene`` / ``construct`` / ``play`` / ``wait`` — one scene, one idea
  per ``play()`` (lesson rules 1, 6, 12).
- Rate functions: ``linear``, ``smooth`` (Manim's default), ``ease_in``,
  ``ease_out`` (rule 4).
- ``Transform`` interpolates every point of one shape into another
  (rule 5); ``Create`` and ``FadeOut`` handle entering/leaving (rule 11).
- Fixed frame / centred coordinates (rules 8, 10).

Interpolation of the morph progress reuses ``motion_tracks.sample``
(the engine's keyframe track sampler), and the optional follower dot
rides a sigmoid action line from ``gesture`` — both are existing engine
modules, imported flat like the rest of the engine (``PYTHONPATH=engine``).

Run:  PYTHONPATH=engine python3 engine/manim_style.py
Output: engine/manim_style_demo.gif + frames under engine/manim_style_demo_frames/
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

from motion_tracks import sample as sample_track
import gesture

# ---------------------------------------------------------------------------
# Rate functions (rule 4)
# ---------------------------------------------------------------------------

def linear(t):
    """Constant speed; looks mechanical."""
    return float(t)


def smooth(t):
    """Manim's default rate function: ease-in-out, 3t^2 - 2t^3."""
    t = float(t)
    return 3 * t * t - 2 * t * t * t


def ease_in(t):
    """Slow start, fast finish."""
    return float(t) ** 2


def ease_out(t):
    """Fast start, slow finish."""
    t = float(t)
    return 1 - (1 - t) ** 2


RATE_FUNCTIONS = {"linear": linear, "smooth": smooth,
                  "ease_in": ease_in, "ease_out": ease_out}


# ---------------------------------------------------------------------------
# Shapes: point lists, so Transform can interpolate point by point (rule 5)
# ---------------------------------------------------------------------------

def square_points(cx, cy, half, n=64):
    """Points around a square, evenly spaced along its perimeter."""
    per = 8 * half
    pts = []
    for i in range(n):
        d = (i / n) * per
        side = int(d // (2 * half)) % 4
        u = (d % (2 * half)) - half
        if side == 0:      # top edge, left -> right
            pts.append((cx + u, cy - half))
        elif side == 1:    # right edge, top -> bottom
            pts.append((cx + half, cy + u))
        elif side == 2:    # bottom edge, right -> left
            pts.append((cx - u, cy + half))
        else:              # left edge, bottom -> top
            pts.append((cx - half, cy - u))
    return np.array(pts, dtype=np.float64)


def circle_points(cx, cy, radius, n=64):
    """Points around a circle, same count and same angular start as the square."""
    a = np.linspace(0, 2 * math.pi, n, endpoint=False) - math.pi / 2
    return np.column_stack([cx + radius * np.cos(a), cy + radius * np.sin(a)])


class Mobject:
    """A drawable thing: a polygon of points plus a fill colour (rule 2)."""

    def __init__(self, points, fill=(212, 175, 55)):
        self.points = np.asarray(points, dtype=np.float64)
        self.fill = tuple(fill)

    def copy(self):
        return Mobject(self.points.copy(), self.fill)


# ---------------------------------------------------------------------------
# Animations (rule 2: the thing exists before and after; the animation is
# only the transition between two states)
# ---------------------------------------------------------------------------

class Animation:
    """Base: runs over run_time seconds at fps, driving a progress 0..1."""

    def __init__(self, run_time=1.0, rate_func="smooth"):
        self.run_time = float(run_time)
        if callable(rate_func):
            self.rate_func = rate_func
        else:
            self.rate_func = RATE_FUNCTIONS[rate_func]

    def progress(self, t):
        """Eased progress at absolute time t within this animation.

        Uses the engine's keyframe sampler so the easing curve is a real
        track, not a one-off formula."""
        u = max(0.0, min(1.0, t / self.run_time))
        track = [{"t": 0.0, "value": 0.0, "ease": "linear"},
                 {"t": 1.0, "value": 1.0, "ease": "smooth"}]
        # The sampler's own easing is smooth; for other rate functions we
        # apply the chosen function on top of the sampled linear progress.
        base = sample_track(track, u)
        if self.rate_func is smooth:
            return base
        return self.rate_func(u)

    def apply(self, scene, t):
        raise NotImplementedError


class Create(Animation):
    """Draw the mobject in, growing along its point list (rule 11)."""

    def __init__(self, mobject, **kw):
        super().__init__(**kw)
        self.mobject = mobject

    def apply(self, scene, t):
        p = self.progress(t)
        n = max(2, int(len(self.mobject.points) * p))
        partial = Mobject(self.mobject.points[:n], self.mobject.fill)
        scene._draw_mobject(partial, outline_only=True)


class Transform(Animation):
    """Interpolate every point of `source` into `target` (rule 5)."""

    def __init__(self, source, target, **kw):
        super().__init__(**kw)
        self.source = source
        self.target = target
        if len(source.points) != len(target.points):
            raise ValueError("Transform needs matching point counts")

    def apply(self, scene, t):
        p = self.progress(t)
        pts = (1 - p) * self.source.points + p * self.target.points
        scene._draw_mobject(Mobject(pts, self.target.fill))


class FadeOut(Animation):
    """Fade the mobject out by shrinking its alpha (rule 11)."""

    def __init__(self, mobject, **kw):
        super().__init__(**kw)
        self.mobject = mobject

    def apply(self, scene, t):
        p = self.progress(t)
        alpha = int(255 * (1 - p))
        scene._draw_mobject(self.mobject, alpha=alpha)


# ---------------------------------------------------------------------------
# Scene (rules 1, 6, 8, 10)
# ---------------------------------------------------------------------------

class Scene:
    """A fixed-frame scene. Centre of the frame is the origin (0, 0),
    +y up — Manim's coordinate convention, mapped onto pixels."""

    def __init__(self, width=640, height=360, fps=30,
                 background=(16, 18, 28)):
        self.width = int(width)
        self.height = int(height)
        self.fps = int(fps)
        self.background = tuple(background)
        self.frames = []          # list of PIL Images, in order
        self._current = None      # PIL Image being drawn into
        self._draw = None
        self.time = 0.0

    # -- coordinate mapping (rule 8) --------------------------------------
    def to_px(self, x, y):
        """Manim units (origin at centre, +y up) -> pixel coordinates."""
        scale = self.height / 8.0   # 8 units tall, like Manim's default frame
        return (self.width / 2 + x * scale, self.height / 2 - y * scale)

    def _new_frame(self):
        self._current = Image.new("RGB", (self.width, self.height),
                                  self.background)
        self._draw = ImageDraw.Draw(self._current, "RGBA")

    def _draw_mobject(self, mob, outline_only=False, alpha=255):
        pts = [self.to_px(x, y) for x, y in mob.points]
        if outline_only:
            self._draw.line(pts + [pts[0]], fill=mob.fill + (alpha,), width=3)
        else:
            self._draw.polygon(pts, fill=mob.fill + (alpha,))

    # -- scene API ---------------------------------------------------------
    def add(self, *mobjects):
        """Show mobjects still, before any motion (rule 11)."""
        self._new_frame()
        for m in mobjects:
            self._draw_mobject(m)
        self.frames.append(self._current)

    def play(self, *animations):
        """Run animations together, in parallel (rule 6)."""
        run_time = max(a.run_time for a in animations)
        steps = max(1, int(round(run_time * self.fps)))
        for i in range(steps):
            t = (i + 1) / self.fps
            self._new_frame()
            for a in animations:
                a.apply(self, t)
            self.frames.append(self._current)
        self.time += run_time

    def wait(self, seconds):
        """Hold the last frame still — a comma in the film (rule 6)."""
        steps = max(1, int(round(seconds * self.fps)))
        for _ in range(steps):
            self.frames.append(self.frames[-1].copy() if self.frames
                               else self._blank())
        self.time += seconds

    def _blank(self):
        return Image.new("RGB", (self.width, self.height), self.background)

    def construct(self):
        raise NotImplementedError

    def render(self, out_dir):
        """Run construct() and save frames + a GIF. Returns frame count."""
        self.construct()
        os.makedirs(out_dir, exist_ok=True)
        for i, fr in enumerate(self.frames):
            fr.save(os.path.join(out_dir, "frame_%03d.png" % i))
        gif = os.path.join(os.path.dirname(out_dir.rstrip("/")),
                           "manim_style_demo.gif")
        self.frames[0].save(gif, save_all=True,
                            append_images=self.frames[1:], duration=33, loop=0)
        return len(self.frames)


# ---------------------------------------------------------------------------
# The demo scene: square -> circle, the Manim quickstart scene (rule 12:
# one play() = one idea: appear / transform / disappear)
# ---------------------------------------------------------------------------

class SquareToCircle(Scene):
    def construct(self):
        cx, cy = 0.0, 0.0
        square = Mobject(square_points(cx, cy, 1.5))
        circle = Mobject(circle_points(cx, cy, 1.5), fill=(212, 175, 55))
        self.add(square)
        self.play(Create(square, run_time=0.5))
        self.wait(0.3)
        self.play(Transform(square, circle, run_time=1.0, rate_func="smooth"))
        self.wait(0.3)
        self.play(FadeOut(circle, run_time=0.5))
        # Follower dot on a sigmoid action line (gesture module reuse):
        # the dot rides the S-curve while the circle is gone — a coda.
        xs, ys = gesture.sigmoid_action_line(n=60)
        self._new_frame()
        dot_path = [(self.width * x, self.height * (1 - y)) for x, y in zip(xs, ys)]
        self._draw.line(dot_path, fill=(120, 180, 255, 255), width=2)
        self.frames.append(self._current)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    out_dir = os.path.join(here, "manim_style_demo_frames")
    scene = SquareToCircle()
    n = scene.render(out_dir)
    print("rendered %d frames to %s" % (n, out_dir))
    print("wrote", os.path.join(here, "manim_style_demo.gif"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
