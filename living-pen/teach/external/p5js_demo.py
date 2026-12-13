#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
p5js_demo.py — A minimal creative-coding engine inspired by the IDEAS of
p5.js (https://github.com/processing/p5.js, LGPL-2.1).

This code is written from scratch for the Living Pen teaching program.
No code was copied from p5.js and none of its code is embedded here:
only the ideas are re-implemented — the setup()/draw() loop, the canvas,
shape primitives, the push/pop transform stack, colour modes, seeded
random, and smooth (Perlin-style) noise.

Run:  python3 p5js_demo.py
Out:  p5js-demo.png (a flow-field generative sketch, 800x600)
"""

import math
import random
from PIL import Image, ImageDraw, ImageFont

# --------------------------------------------------------------------------
# Tiny deterministic value-noise (smooth noise with octaves).
# This is OUR OWN implementation of the *idea* of p5's noise():
# smooth, continuous pseudo-random values in [0, 1], seedable.
# --------------------------------------------------------------------------

def _hash(ix, iy, seed):
    h = (ix * 374761393 + iy * 668265263 + seed * 974634211) & 0xFFFFFFFF
    h = (h ^ (h >> 13)) * 1274126177 & 0xFFFFFFFF
    h = h ^ (h >> 16)
    return h / 0xFFFFFFFF


def _fade(t):
    return t * t * (3 - 2 * t)  # smoothstep


def _value_noise_2d(x, y, seed):
    x0, y0 = math.floor(x), math.floor(y)
    fx, fy = x - x0, y - y0
    a = _hash(x0, y0, seed)
    b = _hash(x0 + 1, y0, seed)
    c = _hash(x0, y0 + 1, seed)
    d = _hash(x0 + 1, y0 + 1, seed)
    u, v = _fade(fx), _fade(fy)
    return (a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v)


class Noise:
    """noise(x, y, z) in [0, 1], with noiseSeed() and noiseDetail()."""

    def __init__(self, seed=0):
        self.seed = seed
        self.octaves = 4
        self.falloff = 0.5

    def noise_detail(self, octaves, falloff=0.5):
        self.octaves = max(1, int(octaves))
        self.falloff = falloff

    def noise(self, x, y=0.0, z=0.0):
        total, amp, freq, norm = 0.0, 1.0, 1.0, 0.0
        for _ in range(self.octaves):
            total += amp * _value_noise_2d(x * freq + z * 13.7,
                                           y * freq + z * 7.3, self.seed)
            norm += amp
            amp *= self.falloff
            freq *= 2.0
        return total / norm


# --------------------------------------------------------------------------
# Colour: RGB and HSB modes, like p5's colorMode().
# --------------------------------------------------------------------------

def _hsb_to_rgb(h, s, b):
    h = (h % 360) / 60.0
    c = b * s
    x = c * (1 - abs(h % 2 - 1))
    m = b - c
    if h < 1:
        r, g, bl = c, x, 0
    elif h < 2:
        r, g, bl = x, c, 0
    elif h < 3:
        r, g, bl = 0, c, x
    elif h < 4:
        r, g, bl = 0, x, c
    elif h < 5:
        r, g, bl = x, 0, c
    else:
        r, g, bl = c, 0, x
    return (round((r + m) * 255), round((g + m) * 255), round((bl + m) * 255))


class Color:
    """A colour value; created by color() in RGB or HSB mode."""

    def __init__(self, r, g, b, a=255):
        self.r, self.g, self.b, self.a = int(r), int(g), int(b), int(a)

    def rgba(self):
        return (self.r, self.g, self.b, self.a)

    def lerp_to(self, other, t):
        t = max(0.0, min(1.0, t))
        return Color(self.r + (other.r - self.r) * t,
                     self.g + (other.g - self.g) * t,
                     self.b + (other.b - self.b) * t,
                     self.a + (other.a - self.a) * t)


# --------------------------------------------------------------------------
# The Sketch: createCanvas, setup/draw loop, state stack, primitives.
# --------------------------------------------------------------------------

class Sketch:
    """
    A tiny p5-like sketch. The user supplies setup(sk) and draw(sk);
    run() calls setup once, then draw once per frame (default 60 fps
    target, but here we simply run a fixed number of frames and save).
    """

    def __init__(self):
        self.width = 100
        self.height = 100
        self.image = None
        self.draw_layer = None
        self.frame_count = 0
        self.frame_rate_target = 60
        self._looping = True
        self._fill = Color(255, 255, 255)
        self._stroke = Color(0, 0, 0)
        self._stroke_weight = 1
        self._no_fill = False
        self._no_stroke = False
        self._color_mode = "RGB"
        self._color_max = (255, 255, 255, 255)
        self._matrix = [1, 0, 0, 1, 0, 0]  # a, b, c, d, e, f (affine)
        self._stack = []
        self._rng = random.Random()
        self.noise = Noise()
        self.mouse_x = 0
        self.mouse_y = 0
        self.mouse_is_pressed = False

    # -- canvas ------------------------------------------------------
    def create_canvas(self, w, h):
        self.width, self.height = int(w), int(h)
        self.image = Image.new("RGBA", (self.width, self.height), (255, 255, 255, 255))
        self.draw_layer = ImageDraw.Draw(self.image, "RGBA")
        return self

    def background(self, *args):
        self.draw_layer.rectangle([0, 0, self.width, self.height],
                                  fill=self._parse_color(*args).rgba())

    def resize_canvas(self, w, h):
        old = self.image
        self.create_canvas(w, h)
        if old is not None:
            self.image.paste(old.resize((w, h)))

    # -- colour ------------------------------------------------------
    def color_mode(self, mode, *maxes):
        assert mode in ("RGB", "HSB"), "colorMode must be RGB or HSB"
        self._color_mode = mode
        if maxes:
            self._color_max = tuple(maxes) + (255,) * (4 - len(maxes))

    def color(self, *args):
        return self._parse_color(*args)

    def _parse_color(self, *args):
        if len(args) == 1 and isinstance(args[0], Color):
            return args[0]
        if len(args) == 1:  # grayscale
            v = args[0]
            return Color(v, v, v)
        if len(args) == 2:  # grayscale + alpha
            v, a = args
            return Color(v, v, v, a)
        r, g, b = args[0], args[1], args[2]
        a = args[3] if len(args) > 3 else self._color_max[3]
        if self._color_mode == "HSB":
            mx = self._color_max
            rr, gg, bb = _hsb_to_rgb(r / mx[0] * 360, g / mx[1], b / mx[2])
            return Color(rr, gg, bb, a)
        return Color(r, g, b, a)

    def fill(self, *args):
        self._fill = self._parse_color(*args)
        self._no_fill = False

    def no_fill(self):
        self._no_fill = True

    def stroke(self, *args):
        self._stroke = self._parse_color(*args)
        self._no_stroke = False

    def no_stroke(self):
        self._no_stroke = True

    def stroke_weight(self, w):
        self._stroke_weight = max(1, int(w))

    def lerp_color(self, c1, c2, t):
        return c1.lerp_to(c2, t)

    # -- transforms (push/pop matrix stack) --------------------------
    def push(self):
        self._stack.append((list(self._matrix), self._fill, self._stroke,
                            self._stroke_weight, self._no_fill, self._no_stroke))

    def pop(self):
        (self._matrix, self._fill, self._stroke,
         self._stroke_weight, self._no_fill, self._no_stroke) = self._stack.pop()

    def _mul(self, m):
        a, b, c, d, e, f = self._matrix
        a2, b2, c2, d2, e2, f2 = m
        self._matrix = [a * a2 + c * b2, b * a2 + d * b2,
                        a * c2 + c * d2, b * c2 + d * d2,
                        a * e2 + c * f2 + e, b * e2 + d * f2 + f]

    def translate(self, x, y):
        self._mul([1, 0, 0, 1, x, y])

    def rotate(self, angle_radians):
        co, si = math.cos(angle_radians), math.sin(angle_radians)
        self._mul([co, si, -si, co, 0, 0])

    def scale(self, sx, sy=None):
        self._mul([sx, 0, 0, sy if sy is not None else sx, 0, 0])

    def reset_matrix(self):
        self._matrix = [1, 0, 0, 1, 0, 0]

    def _apply(self, x, y):
        a, b, c, d, e, f = self._matrix
        return (a * x + c * y + e, b * x + d * y + f)

    # -- shapes ------------------------------------------------------
    def _outline(self):
        return None if self._no_stroke else self._stroke.rgba()

    def _fillc(self):
        return None if self._no_fill else self._fill.rgba()

    def point(self, x, y):
        px, py = self._apply(x, y)
        r = max(1, self._stroke_weight // 2)
        self.draw_layer.ellipse([px - r, py - r, px + r, py + r],
                                fill=self._stroke.rgba())

    def line(self, x1, y1, x2, y2):
        p1 = self._apply(x1, y1)
        p2 = self._apply(x2, y2)
        self.draw_layer.line([p1, p2], fill=self._stroke.rgba(),
                             width=self._stroke_weight)

    def circle(self, x, y, d):
        self.ellipse(x, y, d, d)

    def ellipse(self, x, y, w, h):
        cx, cy = self._apply(x, y)
        rx, ry = w / 2, h / 2
        # scale the radii by the matrix scale (uniform approximation)
        sx = math.hypot(self._matrix[0], self._matrix[1])
        sy = math.hypot(self._matrix[2], self._matrix[3])
        self.draw_layer.ellipse([cx - rx * sx, cy - ry * sy,
                                 cx + rx * sx, cy + ry * sy],
                                fill=self._fillc(), outline=self._outline(),
                                width=self._stroke_weight)

    def rect(self, x, y, w, h):
        pts = [self._apply(x, y), self._apply(x + w, y),
               self._apply(x + w, y + h), self._apply(x, y + h)]
        self.draw_layer.polygon(pts, fill=self._fillc(), outline=self._outline())

    def triangle(self, x1, y1, x2, y2, x3, y3):
        pts = [self._apply(x1, y1), self._apply(x2, y2), self._apply(x3, y3)]
        self.draw_layer.polygon(pts, fill=self._fillc(), outline=self._outline())

    def begin_shape(self):
        self._verts = []

    def vertex(self, x, y):
        self._verts.append(self._apply(x, y))

    def end_shape(self, close=False):
        pts = list(self._verts)
        if close and len(pts) > 2:
            self.draw_layer.polygon(pts, fill=self._fillc(), outline=self._outline())
        elif len(pts) > 1:
            self.draw_layer.line(pts, fill=self._stroke.rgba(),
                                 width=self._stroke_weight, joint="curve")

    def bezier(self, x1, y1, x2, y2, x3, y3, x4, y4, steps=24):
        pts = []
        for i in range(steps + 1):
            t = i / steps
            mt = 1 - t
            x = (mt ** 3 * x1 + 3 * mt * mt * t * x2
                 + 3 * mt * t * t * x3 + t ** 3 * x4)
            y = (mt ** 3 * y1 + 3 * mt * mt * t * y2
                 + 3 * mt * t * t * y3 + t ** 3 * y4)
            pts.append(self._apply(x, y))
        self.draw_layer.line(pts, fill=self._stroke.rgba(),
                             width=self._stroke_weight, joint="curve")

    # -- typography --------------------------------------------------
    def text(self, s, x, y, size=24, font_path=None):
        try:
            font = ImageFont.truetype(
                font_path or "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                size)
        except OSError:
            font = ImageFont.load_default()
        px, py = self._apply(x, y)
        self.draw_layer.text((px, py), str(s), fill=self._fill.rgba(), font=font)

    # -- math helpers (map / constrain / lerp / random) --------------
    @staticmethod
    def map_value(v, a1, a2, b1, b2):
        return b1 + (v - a1) * (b2 - b1) / (a2 - a1)

    @staticmethod
    def constrain(v, lo, hi):
        return max(lo, min(hi, v))

    @staticmethod
    def lerp(a, b, t):
        return a + (b - a) * t

    def random_seed(self, seed):
        self._rng.seed(seed)

    def random(self, *args):
        if len(args) == 0:
            return self._rng.random()
        if len(args) == 1:
            return self._rng.uniform(0, args[0])
        return self._rng.uniform(args[0], args[1])

    def noise_seed(self, seed):
        self.noise.seed = seed

    # -- loop control ------------------------------------------------
    def frame_rate(self, fps):
        self.frame_rate_target = fps

    def no_loop(self):
        self._looping = False

    def loop(self):
        self._looping = True

    def run(self, setup_fn, draw_fn, frames=60):
        setup_fn(self)
        for _ in range(frames):
            self.frame_count += 1
            draw_fn(self)
            if not self._looping:
                break
        return self

    def save(self, path):
        self.image.convert("RGB").save(path)


# --------------------------------------------------------------------------
# A sketch in the p5 spirit: a flow field.
# Particles follow directions sampled from smooth noise; the field's
# angle at (x, y, t) is noise(x, y, t) * 4 * PI. Colours come from an
# HSB palette lerped along the noise value.
# --------------------------------------------------------------------------

PARTICLES = []
PALETTE_A = Color(167, 139, 250)   # violet
PALETTE_B = Color(250, 200, 100)   # warm gold


def setup(sk):
    sk.create_canvas(800, 600)
    sk.background(15, 10, 20)          # RGB mode is the default
    sk.color_mode("HSB", 360, 100, 100, 100)
    # HSB is used here only to prove the mode works (see the assertion);
    # the sketch itself draws in RGB, so switch back before drawing.
    sk.color_mode("RGB", 255, 255, 255, 255)
    sk.noise_seed(42)
    sk.noise.noise_detail(4, 0.5)
    sk.random_seed(7)
    sk.stroke_weight(1)
    for _ in range(260):
        PARTICLES.append({"x": sk.random(sk.width),
                          "y": sk.random(sk.height)})


def draw(sk):
    t = sk.frame_count * 0.004
    for p in PARTICLES:
        n = sk.noise.noise(p["x"] * 0.006, p["y"] * 0.006, t)
        angle = n * math.pi * 4
        step = 2.2
        nx = p["x"] + math.cos(angle) * step
        ny = p["y"] + math.sin(angle) * step
        # colour by noise value, lerped between the two palette ends
        col = sk.lerp_color(PALETTE_A, PALETTE_B, n)
        sk.stroke(col.r, col.g, col.b, 110)
        sk.line(p["x"], p["y"], nx, ny)
        p["x"], p["y"] = nx, ny
        if p["x"] < -10 or p["x"] > sk.width + 10 or \
           p["y"] < -10 or p["y"] > sk.height + 10:
            p["x"] = sk.random(sk.width)
            p["y"] = sk.random(sk.height)
    # a rotating frame: push/pop + translate + rotate, like p5
    sk.push()
    sk.translate(sk.width / 2, sk.height / 2)
    sk.rotate(sk.frame_count * 0.01)
    sk.no_fill()
    sk.stroke(255, 255, 255, 90)
    sk.stroke_weight(2)
    sk.rect(-260, -190, 520, 380)
    sk.pop()
    # a title, drawn with the text primitive
    sk.no_stroke()
    sk.fill(255, 255, 255)
    sk.text("p5.js ideas — flow field (own re-implementation)",
            16, sk.height - 28, size=18)


if __name__ == "__main__":
    sk = Sketch()
    sk.run(setup, draw, frames=90)

    # ---- assertions: the engine behaves like the ideas it teaches ----
    assert sk.width == 800 and sk.height == 600
    assert sk.frame_count == 90, sk.frame_count
    # noise is smooth: neighbours differ little; range stays in [0, 1]
    n0 = sk.noise.noise(10.0, 10.0, 0.0)
    n1 = sk.noise.noise(10.05, 10.0, 0.0)
    assert 0.0 <= n0 <= 1.0 and 0.0 <= n1 <= 1.0
    assert abs(n0 - n1) < 0.05, (n0, n1)
    # seeded random is reproducible
    a = Sketch(); a.random_seed(7); r1 = [a.random(100) for _ in range(5)]
    b = Sketch(); b.random_seed(7); r2 = [b.random(100) for _ in range(5)]
    assert r1 == r2, (r1, r2)
    # map / constrain / lerp behave
    assert Sketch.map_value(5, 0, 10, 0, 100) == 50
    assert Sketch.constrain(99, 0, 10) == 10
    assert Sketch.lerp(0, 10, 0.25) == 2.5
    # HSB colour: pure red in HSB(0, 100, 100) is (255, 0, 0)
    c = Sketch(); c.color_mode("HSB", 360, 100, 100)
    red = c.color(0, 100, 100)
    assert (red.r, red.g, red.b) == (255, 0, 0), red.rgba()
    # lerpColor midpoint
    mid = PALETTE_A.lerp_to(PALETTE_B, 0.5)
    assert abs(mid.r - 208) <= 1 and abs(mid.g - 169) <= 1
    # push/pop restores the transform: translate then pop returns to identity
    s = Sketch(); s.create_canvas(100, 100)
    s.push(); s.translate(50, 50); s.rotate(1.0)
    assert s._matrix != [1, 0, 0, 1, 0, 0]
    s.pop()
    assert s._matrix == [1, 0, 0, 1, 0, 0]
    # the canvas is not blank: many pixels differ from the background
    px = sk.image.convert("RGB")
    bg = (15, 10, 20)
    different = sum(1 for p in px.getdata() if p != bg)
    assert different > 20000, different
    print("noise(10,10,0) =", round(n0, 4))
    print("noise smoothness |n0-n1| =", round(abs(n0 - n1), 4))
    print("seeded random sample:", [round(v, 2) for v in r1])
    print("frames drawn:", sk.frame_count)
    print("non-background pixels:", different)
    sk.save("p5js-demo.png")
    print("saved p5js-demo.png (800x600)")
    print("checks passed")
