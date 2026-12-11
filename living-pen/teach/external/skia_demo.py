#!/usr/bin/env python3
"""skia_demo.py — a miniature Skia, written from scratch for the Living Pen.

Re-implements Skia's *ideas* in our own words with Pillow + numpy:
  SkCanvas (save/restore stack, matrix, clip) · SkPaint (style, stroke,
  shader, blend mode, image filter) · SkPath (verbs, beziers, fill rules)
  · SkShader (linear/radial gradient, image tile) · SkFont (typeface,
  size, edging, measure) · SkColorSpace (sRGB <-> linear, premultiplied
  alpha) · SkImageFilter (offscreen + blur + drop shadow).

NOT Skia code: no Skia source was copied. Skia itself is BSD-3-Clause
(google/skia, LICENSE file); this teaching re-implementation is original.

Run:  python3 skia_demo.py
Out:  skia-demo.png  (900 x 700)
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = "skia-demo.png"
W, H = 900, 700
SS = 4  # supersample factor: our stand-in for Skia's analytic antialiasing

# ---------------------------------------------------------------- colors
def srgb_to_linear(c):
    """SkColorSpace: sRGB transfer function -> linear light (per channel)."""
    c = np.asarray(c, dtype=np.float64)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)

def linear_to_srgb(c):
    c = np.asarray(c, dtype=np.float64)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)

def premul(rgba):
    """Skia stores pixels premultiplied: rgb *= a. Unpremultiplied paint
    colors become premultiplied at draw time."""
    r, g, b, a = [float(v) for v in rgba]
    return (r * a, g * a, b * a, a)

def unpremul(rgba):
    r, g, b, a = [float(v) for v in rgba]
    if a == 0:
        return (0.0, 0.0, 0.0, 0.0)
    return (r / a, g / a, b / a, a)

# ---------------------------------------------------------------- matrix
class Matrix:
    """SkMatrix: 3x3 affine, column-vector convention, like Skia's."""

    def __init__(self, m=None):
        self.m = np.eye(3) if m is None else np.array(m, dtype=float)

    @staticmethod
    def translate(tx, ty):
        return Matrix([[1, 0, tx], [0, 1, ty], [0, 0, 1]])

    @staticmethod
    def scale(sx, sy):
        return Matrix([[sx, 0, 0], [0, sy, 0], [0, 0, 1]])

    @staticmethod
    def rotate(deg):
        r = math.radians(deg)
        c, s = math.cos(r), math.sin(r)
        return Matrix([[c, -s, 0], [s, c, 0], [0, 0, 1]])

    def concat(self, other):  # self * other: other applied first
        return Matrix(self.m @ other.m)

    def map(self, x, y):
        v = self.m @ np.array([x, y, 1.0])
        return float(v[0]), float(v[1])

# ---------------------------------------------------------------- shaders
class Shader:
    def color_at(self, x, y):
        raise NotImplementedError

class LinearGradientShader(Shader):
    """SkShaders gradient, linear: color = lerp(stops) along (p0 -> p1).
    Tile modes: clamp / repeat / mirror (SkTileMode)."""

    def __init__(self, p0, p1, colors, positions=None, tile="clamp"):
        self.p0, self.p1 = np.array(p0, float), np.array(p1, float)
        self.colors = np.array(colors, float)  # N x 4, 0..1 unpremultiplied
        self.positions = (np.linspace(0, 1, len(colors)) if positions is None
                          else np.array(positions, float))
        self.tile = tile
        self._d = self.p1 - self.p0
        self._len2 = float(self._d @ self._d)

    def _t(self, x, y):
        p = np.array([x, y], float) - self.p0
        t = float(p @ self._d) / self._len2
        if self.tile == "clamp":
            t = min(max(t, 0.0), 1.0)
        elif self.tile == "repeat":
            t = t % 1.0
        elif self.tile == "mirror":
            t = t % 2.0
            t = 2.0 - t if t > 1.0 else t
        return t

    def color_at(self, x, y):
        t = self._t(x, y)
        out = np.zeros(4)
        for c in range(4):
            out[c] = np.interp(t, self.positions, self.colors[:, c])
        return tuple(out)

class RadialGradientShader(Shader):
    def __init__(self, center, radius, colors, positions=None, tile="clamp"):
        self.cx, self.cy = center
        self.r = radius
        self.colors = np.array(colors, float)
        self.positions = (np.linspace(0, 1, len(colors)) if positions is None
                          else np.array(positions, float))
        self.tile = tile

    def color_at(self, x, y):
        t = math.hypot(x - self.cx, y - self.cy) / self.r
        if self.tile == "clamp":
            t = min(max(t, 0.0), 1.0)
        elif self.tile == "repeat":
            t = t % 1.0
        elif self.tile == "mirror":
            t = t % 2.0
            t = 2.0 - t if t > 1.0 else t
        return tuple(np.interp(t, self.positions, self.colors[:, c])
                     for c in range(4))

class ImageShader(Shader):
    """SkShaders::Image: sample an image, tiled by SkTileMode."""

    def __init__(self, image, tile_x="repeat", tile_y="repeat"):
        self.img = image.convert("RGBA")
        self.w, self.h = self.img.size
        self.tile_x, self.tile_y = tile_x, tile_y
        self.px = np.asarray(self.img, dtype=float) / 255.0

    def _wrap(self, v, n, mode):
        if mode == "clamp":
            return min(max(int(v), 0), n - 1)
        if mode == "mirror":
            v = int(v) % (2 * n)
            return 2 * n - 1 - v if v >= n else v
        return int(v) % n  # repeat

    def color_at(self, x, y):
        ix = self._wrap(x, self.w, self.tile_x)
        iy = self._wrap(y, self.h, self.tile_y)
        return tuple(self.px[iy, ix])

# ---------------------------------------------------------------- paint
class Paint:
    """SkPaint: everything about HOW a draw looks — everything except the
    canvas clip/matrix. Paints are value objects; their effect objects
    (shader, filters) are immutable once attached, as in Skia."""

    FILL, STROKE, STROKE_AND_FILL = "fill", "stroke", "stroke_and_fill"

    def __init__(self, color=(0, 0, 0, 1.0)):
        self.color = tuple(float(v) for v in color)  # unpremultiplied RGBA
        self.style = self.FILL
        self.stroke_width = 1.0
        self.stroke_cap = "butt"     # butt | round | square
        self.stroke_join = "miter"   # miter | round | bevel
        self.antialias = True
        self.blend_mode = "src_over"  # src_over | multiply | screen | plus
        self.shader = None
        self.image_filter = None      # ("blur", sigma) | ("shadow", dx, dy, sigma, color)
        self.alpha = 1.0              # paint alpha modulates shader color

    def with_shader(self, shader):
        p = Paint(self.color); p.__dict__.update(self.__dict__)
        p.shader = shader
        return p

# ---------------------------------------------------------------- path
class Path:
    """SkPath: a verb stream. Move 1pt, Line 1pt, Quad 2pts, Cubic 3pts,
    Close 0pts. Contours start with move; fill rule decides overlaps."""

    def __init__(self, fill_type="nonzero"):
        self.verbs = []   # list of (verb, points...)
        self.fill_type = fill_type  # nonzero | evenodd

    def move_to(self, x, y):
        self.verbs.append(("move", (x, y))); return self

    def line_to(self, x, y):
        self.verbs.append(("line", (x, y))); return self

    def quad_to(self, cx, cy, x, y):
        self.verbs.append(("quad", (cx, cy), (x, y))); return self

    def cubic_to(self, c1x, c1y, c2x, c2y, x, y):
        self.verbs.append(("cubic", (c1x, c1y), (c2x, c2y), (x, y)))
        return self

    def close(self):
        self.verbs.append(("close",)); return self

    @staticmethod
    def rect(x, y, w, h):
        p = Path()
        p.move_to(x, y).line_to(x + w, y).line_to(x + w, y + h).line_to(x, y + h).close()
        return p

    @staticmethod
    def circle(cx, cy, r):
        # Skia approximates circles with 4 cubics; kappa = 4/3 * tan(pi/8)
        k = 0.5522847498307936 * r
        p = Path()
        p.move_to(cx + r, cy)
        p.cubic_to(cx + r, cy + k, cx + k, cy + r, cx, cy + r)
        p.cubic_to(cx - k, cy + r, cx - r, cy + k, cx - r, cy)
        p.cubic_to(cx - r, cy - k, cx - k, cy - r, cx, cy - r)
        p.cubic_to(cx + k, cy - r, cx + r, cy - k, cx + r, cy)
        p.close()
        return p

    def _quad(self, p0, p1, p2, n=16):
        return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
                 (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])
                for t in [i / n for i in range(n + 1)]]

    def _cubic(self, p0, p1, p2, p3, n=24):
        out = []
        for i in range(n + 1):
            t = i / n
            mt = 1 - t
            out.append((mt**3 * p0[0] + 3 * mt * mt * t * p1[0] +
                        3 * mt * t * t * p2[0] + t**3 * p3[0],
                        mt**3 * p0[1] + 3 * mt * mt * t * p1[1] +
                        3 * mt * t * t * p2[1] + t**3 * p3[1]))
        return out

    def contours(self):
        """Flatten to a list of contours, each a list of points."""
        contours, cur, start = [], [], None
        for v in self.verbs:
            if v[0] == "move":
                if cur:
                    contours.append(cur)
                cur, start = [v[1]], v[1]
            elif v[0] == "line":
                cur.append(v[1])
            elif v[0] == "quad":
                cur += self._quad(cur[-1], v[1], v[2])[1:]
            elif v[0] == "cubic":
                cur += self._cubic(cur[-1], v[1], v[2], v[3])[1:]
            elif v[0] == "close":
                if start is not None and cur[-1] != start:
                    cur.append(start)
        if cur:
            contours.append(cur)
        return contours

    def bounds(self):
        pts = [pt for c in self.contours() for pt in c]
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        return (min(xs), min(ys), max(xs), max(ys))

# ---------------------------------------------------------------- font
class Font:
    """SkFont: typeface + size + scale/skew + edging. Text is measured
    before it is drawn; glyphs come from the typeface, not from Skia."""

    def __init__(self, path, size, scale_x=1.0, skew_x=0.0,
                 edging="antialias"):
        self.path, self.size = path, size
        self.scale_x, self.skew_x = scale_x, skew_x
        self.edging = edging  # alias | antialias | subpixel_antialias
        self._pil = ImageFont.truetype(path, int(size))

    def measure_text(self, text):
        """SkFont::measureText: advance width of the whole run."""
        w = self._pil.getlength(text) * self.scale_x
        return w

    def metrics(self):
        asc, desc = self._pil.getmetrics()
        return {"ascent": asc, "descent": desc, "size": self.size}

# ---------------------------------------------------------------- canvas
def _blend(src, dst, mode):
    """SkBlendMode on premultiplied float RGBA arrays (0..1)."""
    s, d = src, dst
    sa, da = s[..., 3:4], d[..., 3:4]
    if mode == "src_over":  # r = s + (1-sa)*d
        return s + (1 - sa) * d
    if mode == "multiply":  # r = s*(1-da) + d*(1-sa) + s*d
        return s * (1 - da) + d * (1 - sa) + s * d
    if mode == "screen":    # r = s + d - s*d
        return s + d - s * d
    if mode == "plus":      # r = min(s + d, 1)
        return np.minimum(s + d, 1.0)
    raise ValueError(mode)

class Canvas:
    """SkCanvas: draws into an SkSurface. Holds a stack of (matrix, clip);
    save()/restore() push/pop it — the single most important discipline
    in Skia-style drawing."""

    def __init__(self, w, h, color=(1, 1, 1, 1)):
        self.w, self.h = w, h
        self.pixels = np.zeros((h, w, 4))  # premultiplied float RGBA
        self.pixels[..., :] = premul(color)
        self._stack = [(Matrix(), None)]  # (matrix, clip rect or None)

    # -- state stack ------------------------------------------------------
    def save(self):
        m, c = self._stack[-1]
        self._stack.append((Matrix(m.m.copy()), c))

    def restore(self):
        assert len(self._stack) > 1, "restore() without save() — unbalanced stack"
        self._stack.pop()

    def translate(self, tx, ty):
        m, c = self._stack[-1]
        self._stack[-1] = (m.concat(Matrix.translate(tx, ty)), c)

    def rotate(self, deg):
        m, c = self._stack[-1]
        self._stack[-1] = (m.concat(Matrix.rotate(deg)), c)

    def scale(self, sx, sy):
        m, c = self._stack[-1]
        self._stack[-1] = (m.concat(Matrix.scale(sx, sy)), c)

    def clip_rect(self, x, y, w, h):
        """clipRect intersects the new rect with the existing clip."""
        m, c = self._stack[-1]
        x0, y0 = m.map(x, y)
        x1, y1 = m.map(x + w, y + h)
        new = (min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))
        if c is None:
            merged = new
        else:
            merged = (max(c[0], new[0]), max(c[1], new[1]),
                      min(c[2], new[2]), min(c[3], new[3]))
        self._stack[-1] = (m, merged)

    # -- raster helpers ---------------------------------------------------
    def _apply_clip(self, layer):
        _, clip = self._stack[-1]
        if clip is None:
            return layer
        x0, y0, x1, y1 = [int(round(v)) for v in clip]
        mask = np.zeros(layer.shape[:2])
        mask[max(y0, 0):max(y1, 0), max(x0, 0):max(x1, 0)] = 1.0
        return layer * mask[..., None]

    def _composite(self, layer, paint):
        layer = self._apply_clip(layer)
        src = layer * paint.alpha
        self.pixels = _blend(src, self.pixels, paint.blend_mode)

    def _supersample(self, draw_fn):
        """Draw at SSx resolution into a layer, then downscale: coverage
        antialiasing. Skia computes exact analytic coverage instead."""
        big = Image.new("RGBA", (self.w * SS, self.h * SS), (0, 0, 0, 0))
        d = ImageDraw.Draw(big)
        draw_fn(d, SS)
        small = big.resize((self.w, self.h), Image.LANCZOS)
        return np.asarray(small, dtype=float) / 255.0

    def _premul_layer(self, arr):
        a = arr[..., 3:4]
        out = arr.copy()
        out[..., :3] = arr[..., :3] * a
        return out

    # -- draw calls -------------------------------------------------------
    def draw_rect(self, x, y, w, h, paint):
        m, _ = self._stack[-1]
        pts = [m.map(px, py) for px, py in
               [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]]
        if paint.shader is None and paint.style == Paint.FILL:
            layer = self._supersample(
                lambda d, s: d.polygon([(px * s, py * s) for px, py in pts],
                                       fill=tuple(int(v * 255) for v in paint.color)))
            self._composite(self._premul_layer(layer), paint)
        elif paint.shader is not None:
            self._draw_shader_shape(pts, paint)
        else:
            self.draw_path(Path.rect(x, y, w, h), paint)

    def _draw_shader_shape(self, pts, paint):
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        x0, y0, x1, y1 = int(min(xs)), int(min(ys)), int(max(xs)) + 1, int(max(ys)) + 1
        yy, xx = np.mgrid[y0:y1, x0:x1]
        cols = np.zeros((y1 - y0, x1 - x0, 4))
        for j in range(y1 - y0):
            for i in range(x1 - x0):
                cols[j, i] = paint.shader.color_at(xx[j, i], yy[j, i])
        # mask: point-in-polygon via supersampled polygon
        mask = self._supersample(
            lambda d, s: d.polygon([(px * s, py * s) for px, py in pts], fill=(255, 255, 255, 255)))
        layer = np.zeros((self.h, self.w, 4))
        layer[y0:y1, x0:x1] = self._premul_layer(cols) * mask[y0:y1, x0:x1, 3:4]
        self._composite(layer, paint)

    def _draw_shader_path(self, contours, fill_type, paint):
        """Fill flattened contours with a shader: sample the shader over
        the bounds, mask by the path coverage (union or even-odd XOR)."""
        xs = [p[0] for c in contours for p in c]
        ys = [p[1] for c in contours for p in c]
        x0, y0, x1, y1 = int(min(xs)), int(min(ys)), int(max(xs)) + 1, int(max(ys)) + 1
        if fill_type == "evenodd":
            mask = np.zeros((self.h, self.w))
            for c in contours:
                m1 = self._supersample(
                    lambda d, s, c=c: d.polygon([(px * s, py * s) for px, py in c],
                                                fill=(255, 255, 255, 255)))
                mask = np.logical_xor(mask > 0.5, m1[..., 3] > 0.5).astype(float)
            mask = mask[y0:y1, x0:x1]
        else:
            mask = self._supersample(
                lambda d, s: [d.polygon([(px * s, py * s) for px, py in c],
                                        fill=(255, 255, 255, 255)) for c in contours])
            mask = mask[y0:y1, x0:x1, 3]
        cols = np.zeros((y1 - y0, x1 - x0, 4))
        for j in range(y1 - y0):
            for i in range(x1 - x0):
                cols[j, i] = paint.shader.color_at(x0 + i, y0 + j)
        layer = np.zeros((self.h, self.w, 4))
        layer[y0:y1, x0:x1] = self._premul_layer(cols) * mask[..., None]
        self._composite(layer, paint)

    def draw_circle(self, cx, cy, r, paint):
        self.draw_path(Path.circle(cx, cy, r), paint)

    def draw_path(self, path, paint):
        m, _ = self._stack[-1]
        contours = [[m.map(x, y) for x, y in c] for c in path.contours()]
        if paint.shader is not None and paint.style == Paint.FILL:
            self._draw_shader_path(contours, path.fill_type, paint)
            return
        if paint.style == Paint.FILL:
            if path.fill_type == "evenodd":
                # even-odd: XOR the per-contour masks
                mask = np.zeros((self.h, self.w))
                for c in contours:
                    m1 = self._supersample(
                        lambda d, s, c=c: d.polygon([(px * s, py * s) for px, py in c],
                                                    fill=(255, 255, 255, 255)))
                    mask = np.logical_xor(mask > 0.5, m1[..., 3] > 0.5).astype(float)
                layer = np.zeros((self.h, self.w, 4))
                layer[..., :] = paint.color
                layer[..., :3] *= 1.0
                layer = self._premul_layer(layer) * mask[..., None]
                self._composite(layer, paint)
            else:
                layer = self._supersample(
                    lambda d, s: [d.polygon([(px * s, py * s) for px, py in c],
                                             fill=tuple(int(v * 255) for v in paint.color))
                                  for c in contours])
                self._composite(self._premul_layer(layer), paint)
        else:  # stroke: outline the flattened contours
            wdt = max(1, int(round(paint.stroke_width * SS)))
            def _stroke(d, s):
                for c in contours:
                    pts = [(px * s, py * s) for px, py in c]
                    d.line(pts, fill=tuple(int(v * 255) for v in paint.color),
                           width=wdt, joint="curve")
            layer = self._supersample(_stroke)
            self._composite(self._premul_layer(layer), paint)

    def draw_text(self, text, x, y, font, paint):
        """drawSimpleText: text is drawn at baseline (x, y). No shaping
        here — Skia shapes via HarfBuzz in sktext; Pillow+raqm does the
        same job for Arabic when available."""
        m, _ = self._stack[-1]
        bx, by = m.map(x, y)
        layer_img = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer_img)
        col = tuple(int(v * 255) for v in paint.color)
        kwargs = {}
        try:
            import PIL.features
            if PIL.features.check("raqm"):
                kwargs = {"direction": "rtl", "language": "ar"} \
                    if any("\u0600" <= ch <= "\u06ff" for ch in text) else {}
        except Exception:
            pass
        d.text((bx, by - font.size), text, font=font._pil, fill=col, **kwargs)
        layer = np.asarray(layer_img, dtype=float) / 255.0
        if paint.image_filter and paint.image_filter[0] == "shadow":
            _, dx, dy, sigma, scol = paint.image_filter
            shadow = Image.fromarray(
                (np.asarray(layer_img)[..., 3]).astype("uint8"))
            shadow = shadow.filter(ImageFilter.GaussianBlur(sigma))
            sh_img = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
            sh_img.paste(Image.new("RGBA", (self.w, self.h),
                                   tuple(int(v * 255) for v in scol)),
                         (int(dx), int(dy)), shadow)
            sh = np.asarray(sh_img, dtype=float) / 255.0
            self._composite(self._premul_layer(sh), Paint((0, 0, 0, 1)))
        self._composite(self._premul_layer(layer), paint)

    def draw_image(self, image, x, y, paint=None):
        paint = paint or Paint()
        m, _ = self._stack[-1]
        bx, by = m.map(x, y)
        layer = np.zeros((self.h, self.w, 4))
        arr = np.asarray(image.convert("RGBA"), dtype=float) / 255.0
        h, w = arr.shape[:2]
        x0, y0 = int(bx), int(by)
        layer[y0:y0 + h, x0:x0 + w] = self._premul_layer(arr)
        self._composite(layer, paint)

    def to_image(self):
        """Unpremultiply for saving: PNG stores straight alpha."""
        out = self.pixels.copy()
        a = out[..., 3:4]
        rgb = np.divide(out[..., :3], a, out=np.zeros_like(out[..., :3]),
                        where=a > 0)
        img = np.concatenate([rgb, a], axis=2)
        return Image.fromarray((np.clip(img, 0, 1) * 255).astype("uint8"), "RGBA")

# ---------------------------------------------------------------- filters
def blur_layer(layer_img, sigma):
    """SkImageFilters::Blur: the filter runs on an offscreen copy of the
    drawing, then the result is composited — never in place."""
    return layer_img.filter(ImageFilter.GaussianBlur(sigma))

# ================================================================= demo
def main():
    c = Canvas(W, H)

    # 1) Linear gradient shader (SkShaders gradient) + tile modes
    grad = LinearGradientShader((40, 40), (860, 40),
                                [(0.75, 0.10, 0.15, 1.0), (0.95, 0.75, 0.15, 1.0),
                                 (0.10, 0.35, 0.75, 1.0)])
    c.draw_rect(40, 40, 820, 90, Paint().with_shader(grad))

    # 2) Radial gradient circle
    rad = RadialGradientShader((200, 260), 110,
                               [(1, 1, 1, 1), (0.10, 0.35, 0.75, 1.0)])
    c.draw_circle(200, 260, 110, Paint().with_shader(rad))

    # 3) Bezier path: quadratic + cubic, filled and stroked
    p = Path()
    p.move_to(380, 180).quad_to(480, 120, 580, 180)
    p.cubic_to(640, 220, 640, 320, 580, 360)
    p.quad_to(480, 410, 380, 360).cubic_to(320, 320, 320, 220, 380, 180).close()
    c.draw_path(p, Paint((0.15, 0.55, 0.30, 1.0)))
    stroke = Paint((0.10, 0.10, 0.10, 1.0)); stroke.style = Paint.STROKE
    stroke.stroke_width = 5
    c.draw_path(p, stroke)

    # 4) Even-odd fill rule: two overlapping contours -> hole
    star = Path(fill_type="evenodd")
    star.move_to(700, 170).line_to(860, 170).line_to(860, 380).line_to(700, 380).close()
    star.move_to(740, 220).line_to(820, 220).line_to(820, 330).line_to(740, 330).close()
    c.draw_path(star, Paint((0.75, 0.10, 0.15, 0.85)))

    # 5) Save/restore + clip + rotate: clipped, rotated stripes
    c.save()
    c.clip_rect(40, 430, 380, 120)
    c.translate(230, 490); c.rotate(25)
    for i in range(-6, 7):
        stripe = Paint((0.10 + 0.05 * (i % 3), 0.35, 0.75, 1.0))
        c.draw_rect(i * 40, -80, 20, 160, stripe)
    c.restore()  # clip and rotation gone; later draws are unaffected

    # 6) Image shader: checker tile
    tile = Image.new("RGBA", (24, 24), (255, 255, 255, 255))
    td = ImageDraw.Draw(tile)
    td.rectangle([0, 0, 11, 11], fill=(30, 30, 30, 255))
    td.rectangle([12, 12, 23, 23], fill=(30, 30, 30, 255))
    ish = ImageShader(tile, "repeat", "repeat")
    c.draw_rect(460, 430, 400, 120, Paint().with_shader(ish))

    # 7) Blend modes: multiply + screen circles over the gradient band
    c.draw_circle(120, 600, 55, Paint((1.0, 0.2, 0.2, 0.8)))
    mult = Paint((0.2, 0.9, 0.2, 0.8)); mult.blend_mode = "multiply"
    c.draw_circle(190, 600, 55, mult)
    scr = Paint((0.2, 0.2, 1.0, 0.8)); scr.blend_mode = "screen"
    c.draw_circle(260, 600, 55, scr)

    # 8) Text: SkFont measure + draw, with drop-shadow image filter
    font = Font("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 44)
    ar_font = Font("/usr/share/fonts/truetype/noto/NotoKufiArabic-Bold.ttf", 40)
    print("measure 'Skia':", font.measure_text("Skia"),
          "| metrics:", font.metrics())
    shadow_paint = Paint((0.10, 0.10, 0.10, 1.0))
    shadow_paint.image_filter = ("shadow", 4, 5, 3, (0, 0, 0, 0.55))
    # Latin glyphs need a Latin font; Arabic needs an Arabic font — one
    # typeface cannot cover both (Skia would fall back per-run; we do it
    # explicitly). Drawing "Skia" in the Kufi font gives tofu boxes.
    c.draw_text("Skia", 420, 640, font, shadow_paint)
    c.draw_text("القلم الحي", 560, 640, ar_font, shadow_paint)

    c.to_image().convert("RGB").save(OUT)
    print("saved:", OUT)

    # ------------------------------------------------- checks (must pass)
    # gradient endpoints: left of band is red-ish, right is blue-ish
    px = np.asarray(c.to_image(), dtype=float) / 255.0
    assert px[80, 60, 0] > 0.5 and px[80, 60, 2] < 0.4, "gradient left end"
    assert px[80, 840, 2] > 0.5 and px[80, 840, 0] < 0.4, "gradient right end"
    # even-odd hole: centre of the inner rect stays background (white)
    assert px[275, 780, 0] > 0.95, "even-odd hole must stay unpainted"
    assert px[200, 720, 0] < 0.9, "even-odd outer ring must be painted"
    # clip: nothing painted below the clipped band's bottom edge
    assert px[560, 100, 0] > 0.95, "clip must contain the stripes"
    # premultiply roundtrip
    assert unpremul(premul((0.5, 0.25, 1.0, 0.5)))[:3] == (0.5, 0.25, 1.0)
    # sRGB <-> linear roundtrip
    assert np.allclose(linear_to_srgb(srgb_to_linear([0.5, 0.2, 0.9])),
                       [0.5, 0.2, 0.9], atol=1e-6)
    # bezier flattening produces many points; circle path is closed
    assert len(Path.circle(0, 0, 10).contours()[0]) > 50
    assert Path.rect(0, 0, 10, 10).bounds() == (0, 0, 10, 10)
    # blend math: src_over of opaque red over white is red
    s = np.array([[[1.0, 0.0, 0.0, 1.0]]]); d = np.array([[[1.0, 1.0, 1.0, 1.0]]])
    assert np.allclose(_blend(s, d, "src_over"), [[[1, 0, 0, 1]]])
    print("checks passed")

if __name__ == "__main__":
    main()
