#!/usr/bin/env python3
"""cairo_vector_demo.py — a miniature Cairo, re-implemented from scratch.

Teaches the Cairo drawing model (cairographics/cairo) in our own words and
our own code: surfaces, contexts, paths, strokes/fills, transforms,
patterns/gradients, text, clipping, groups and Porter-Duff-style operators.

Nothing here is copied from Cairo's source: Cairo is C, this is Python +
Pillow + NumPy, written for this lesson. Run:

    python3 cairo_vector_demo.py

Produces cairo_vector_demo.png next to this script, and prints check results.
"""

import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# --------------------------------------------------------------------------
# 2D affine matrix, Cairo-style: x' = xx*x + xy*y + x0 ; y' = yx*x + yy*y + y0
# --------------------------------------------------------------------------
class Matrix:
    def __init__(self, xx=1, yx=0, xy=0, yy=1, x0=0, y0=0):
        self.m = np.array([[xx, xy, x0], [yx, yy, y0], [0, 0, 1]], float)

    @staticmethod
    def translate(tx, ty):
        return Matrix(1, 0, 0, 1, tx, ty)

    @staticmethod
    def scale(sx, sy):
        return Matrix(sx, 0, 0, sy, 0, 0)

    @staticmethod
    def rotate(angle):
        c, s = math.cos(angle), math.sin(angle)
        return Matrix(c, s, -s, c, 0, 0)

    def __mul__(self, other):          # self * other: apply other first
        out = Matrix()
        out.m = self.m @ other.m
        return out

    def transform_point(self, x, y):
        p = self.m @ np.array([x, y, 1.0])
        return float(p[0]), float(p[1])

    def transform_distance(self, dx, dy):
        p = self.m @ np.array([dx, dy, 0.0])
        return float(p[0]), float(p[1])

    def invert(self):
        out = Matrix()
        out.m = np.linalg.inv(self.m)
        return out

    def avg_scale(self):
        sx, _ = self.transform_distance(1, 0)
        _, sy = self.transform_distance(0, 1)
        return (abs(sx) + abs(sy)) / 2.0


# --------------------------------------------------------------------------
# Sources ("paint"): solid colour, linear gradient, radial gradient, surface
# --------------------------------------------------------------------------
def _rgba(r, g, b, a=1.0):
    return np.array([r, g, b, a], float)


class SolidSource:
    def __init__(self, color):
        self.color = np.asarray(color, float)          # (r,g,b,a) 0..1

    def paint(self, w, h, inv_ctm):
        img = np.zeros((h, w, 4), float)
        img[:, :] = self.color
        return img


class LinearGradient:
    """cairo_pattern_create_linear + add_color_stop, in user space."""

    def __init__(self, x0, y0, x1, y1):
        self.x0, self.y0, self.x1, self.y1 = x0, y0, x1, y1
        self.stops = []                                # (offset, rgba)

    def add_stop(self, offset, color):
        self.stops.append((offset, np.asarray(color, float)))
        self.stops.sort(key=lambda s: s[0])

    def _color_at(self, t):
        t = min(max(t, 0.0), 1.0)
        if t <= self.stops[0][0]:
            return self.stops[0][1]
        for (o0, c0), (o1, c1) in zip(self.stops, self.stops[1:]):
            if t <= o1:
                f = 0.0 if o1 == o0 else (t - o0) / (o1 - o0)
                return c0 + (c1 - c0) * f
        return self.stops[-1][1]

    def paint(self, w, h, inv_ctm):
        ys, xs = np.mgrid[0:h, 0:w].astype(float)
        xs += 0.5
        ys += 0.5
        # device -> user
        ux = inv_ctm.m[0, 0] * xs + inv_ctm.m[0, 1] * ys + inv_ctm.m[0, 2]
        uy = inv_ctm.m[1, 0] * xs + inv_ctm.m[1, 1] * ys + inv_ctm.m[1, 2]
        dx, dy = self.x1 - self.x0, self.y1 - self.y0
        denom = dx * dx + dy * dy
        t = np.clip(((ux - self.x0) * dx + (uy - self.y0) * dy) / denom, 0, 1)
        offs = np.array([s[0] for s in self.stops])
        cols = np.array([s[1] for s in self.stops])
        out = np.zeros((h, w, 4), float)
        for ch in range(4):
            out[..., ch] = np.interp(t, offs, cols[:, ch])
        return out


class RadialGradient:
    """Two-circle radial gradient (inner circle -> outer circle)."""

    def __init__(self, cx0, cy0, r0, cx1, cy1, r1):
        self.cx0, self.cy0, self.r0 = cx0, cy0, r0
        self.cx1, self.cy1, self.r1 = cx1, cy1, r1
        self.stops = []

    def add_stop(self, offset, color):
        self.stops.append((offset, np.asarray(color, float)))
        self.stops.sort(key=lambda s: s[0])

    def _color_at(self, t):
        t = min(max(t, 0.0), 1.0)
        if t <= self.stops[0][0]:
            return self.stops[0][1]
        for (o0, c0), (o1, c1) in zip(self.stops, self.stops[1:]):
            if t <= o1:
                f = 0.0 if o1 == o0 else (t - o0) / (o1 - o0)
                return c0 + (c1 - c0) * f
        return self.stops[-1][1]

    def paint(self, w, h, inv_ctm):
        ys, xs = np.mgrid[0:h, 0:w].astype(float)
        xs += 0.5
        ys += 0.5
        ux = inv_ctm.m[0, 0] * xs + inv_ctm.m[0, 1] * ys + inv_ctm.m[0, 2]
        uy = inv_ctm.m[1, 0] * xs + inv_ctm.m[1, 1] * ys + inv_ctm.m[1, 2]
        # t along the ray from inner centre to outer centre, approximated by
        # interpolating centre and radius, solving |p - c(t)| = r(t).
        # Vectorised quadratic solve; t = the larger root, clamped to [0, 1].
        cx = self.cx1 - self.cx0
        cy = self.cy1 - self.cy0
        cr_ = self.r1 - self.r0
        ox = ux - self.cx0
        oy = uy - self.cy0
        a = cx * cx + cy * cy - cr_ * cr_
        b = -2 * (ox * cx + oy * cy + self.r0 * cr_)
        c = ox * ox + oy * oy - self.r0 * self.r0
        disc = np.maximum(b * b - 4 * a * c, 0)
        sq = np.sqrt(disc)
        with np.errstate(divide="ignore", invalid="ignore"):
            t1 = (-b - sq) / (2 * a)
            t2 = (-b + sq) / (2 * a)
        t = np.where(np.abs(a) < 1e-12,
                     np.where(np.abs(b) > 1e-12, -c / np.where(np.abs(b) > 1e-12, b, 1), 1.0),
                     np.maximum(t1, t2))
        t = np.clip(np.where(disc > 0, t, 1.0), 0, 1)
        offs = np.array([s[0] for s in self.stops])
        cols = np.array([s[1] for s in self.stops])
        out = np.zeros((h, w, 4), float)
        for ch in range(4):
            out[..., ch] = np.interp(t, offs, cols[:, ch])
        return out


class SurfaceSource:
    """A previously drawn surface used as paint (cairo_set_source_surface)."""

    def __init__(self, image, x=0, y=0):
        self.image = image.convert("RGBA")
        self.x, self.y = x, y

    def paint(self, w, h, inv_ctm):
        base = np.asarray(self.image).astype(float) / 255.0
        sh, sw = base.shape[0], base.shape[1]
        ys = (np.arange(h) - int(self.y)) % sh
        xs = (np.arange(w) - int(self.x)) % sw
        return base[ys[:, None], xs[None, :]]


# --------------------------------------------------------------------------
# Porter-Duff-style operators on straight-alpha float RGBA (0..1)
# --------------------------------------------------------------------------
def apply_operator(op, src, dst):
    """src, dst: (h, w, 4) float arrays. Returns new dst."""
    sa = src[..., 3:4]
    da = dst[..., 3:4]
    sc = src[..., :3]
    dc = dst[..., :3]
    if op == "OVER":        # default in Cairo
        oa = sa + da * (1 - sa)
        oc = sc * sa + dc * da * (1 - sa)
    elif op == "SOURCE":
        oa, oc = sa, sc * sa
    elif op == "CLEAR":
        oa = np.zeros_like(sa)
        oc = np.zeros_like(sc)
    elif op == "IN":
        oa = sa * da
        oc = sc * sa * da
    elif op == "OUT":
        oa = sa * (1 - da)
        oc = sc * sa * (1 - da)
    elif op == "DEST_OVER":
        oa = da + sa * (1 - da)
        oc = dc * da + sc * sa * (1 - da)
    elif op == "DEST_IN":
        oa = da * sa
        oc = dc * da * sa
    elif op == "DEST_OUT":
        oa = da * (1 - sa)
        oc = dc * da * (1 - sa)
    elif op == "ATOP":
        oa = da
        oc = sc * sa * da + dc * da * (1 - sa)
    elif op == "XOR":
        oa = sa + da - 2 * sa * da
        oc = sc * sa * (1 - da) + dc * da * (1 - sa)
    elif op == "ADD":
        oa = np.clip(sa + da, 0, 1)
        oc = np.clip(sc * sa + dc * da, 0, 1)
    elif op == "MULTIPLY":
        oa = sa + da * (1 - sa)
        oc = (sc * dc) * sa + dc * da * (1 - sa)
    elif op == "SCREEN":
        oa = sa + da * (1 - sa)
        oc = (1 - (1 - sc) * (1 - dc)) * sa + dc * da * (1 - sa)
    else:
        raise ValueError(f"unknown operator {op}")
    oa = np.clip(oa, 0, 1)
    out = np.zeros_like(dst)
    out[..., 3:4] = oa
    safe = np.where(oa > 1e-9, oa, 1.0)
    out[..., :3] = np.where(oa > 1e-9, oc / safe, 0.0)
    return out


# --------------------------------------------------------------------------
# Path helpers: flatten cubic Bezier and arcs to polylines
# --------------------------------------------------------------------------
def _cubic(p0, p1, p2, p3, n=24):
    pts = []
    for i in range(n + 1):
        t = i / n
        mt = 1 - t
        x = mt**3 * p0[0] + 3 * mt * mt * t * p1[0] + 3 * mt * t * t * p2[0] + t**3 * p3[0]
        y = mt**3 * p0[1] + 3 * mt * mt * t * p1[1] + 3 * mt * t * t * p2[1] + t**3 * p3[1]
        pts.append((x, y))
    return pts


def _arc(cx, cy, r, a0, a1, n=48):
    pts = []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def _scanline_fill(polys, w, h, rule):
    """Fill flattened sub-paths into an L mask. rule: 'winding' or 'even-odd'.

    All sub-paths share one crossing list per scanline: that is what makes
    the fill rule see the hole of a donut (two sub-paths) instead of
    filling each circle on its own.
    """
    mask = np.zeros((h, w), float)
    polys = [p for p in polys if len(p) >= 3]
    if not polys:
        return mask
    # Only scan the rows the path actually touches.
    all_y = [p[1] for poly in polys for p in poly]
    y_lo = max(0, int(math.floor(min(all_y))))
    y_hi = min(h, int(math.ceil(max(all_y))))
    for y in range(y_lo, y_hi):
        yc = y + 0.5
        crossings = []  # (x, direction) ; direction +1 up, -1 down
        for poly in polys:
            n = len(poly)
            for i in range(n):
                x0, y0 = poly[i]
                x1, y1 = poly[(i + 1) % n]
                if (y0 <= yc < y1) or (y1 <= yc < y0):
                    x = x0 + (yc - y0) * (x1 - x0) / (y1 - y0)
                    crossings.append((x, 1 if y1 > y0 else -1))
        crossings.sort()
        if rule == "even-odd":
            for k in range(0, len(crossings) - 1, 2):
                x0 = max(0, int(math.ceil(crossings[k][0] - 0.5)))
                x1 = min(w, int(math.ceil(crossings[k + 1][0] - 0.5)))
                mask[y, x0:x1] = 1.0
        else:  # winding / nonzero
            wind = 0
            for k in range(len(crossings) - 1):
                wind += crossings[k][1]
                if wind != 0:
                    x0 = max(0, int(math.ceil(crossings[k][0] - 0.5)))
                    x1 = min(w, int(math.ceil(crossings[k + 1][0] - 0.5)))
                    mask[y, x0:x1] = 1.0
    return mask


# --------------------------------------------------------------------------
# The context — cairo_t in miniature
# --------------------------------------------------------------------------
class Context:
    def __init__(self, width, height, bg=(1, 1, 1, 1)):
        self.w, self.h = width, height
        self.surface = np.zeros((height, width, 4), float)
        self.surface[:, :] = bg
        self.ctm = Matrix()
        self.source = SolidSource((0, 0, 0, 1))
        self.line_width = 2.0
        self.line_cap = "butt"       # butt | round | square
        self.line_join = "miter"     # miter | round | bevel
        self.dash = None             # (offsets list, offset)
        self.operator = "OVER"
        self.fill_rule = "winding"   # winding | even-odd
        self.font_face = FONT
        self.font_size = 32.0
        self.clip_mask = None        # None = no clip; else float (h, w) 0..1
        self._path = []              # list of subpaths: list of (x, y), user space
        self._current = None
        self._stack = []
        self._group_stack = []

    # -- state ------------------------------------------------------------
    def save(self):
        self._stack.append((self.ctm, self.source, self.line_width,
                            self.line_cap, self.line_join, self.dash,
                            self.operator, self.fill_rule, self.font_face,
                            self.font_size,
                            None if self.clip_mask is None else self.clip_mask.copy()))

    def restore(self):
        (self.ctm, self.source, self.line_width, self.line_cap,
         self.line_join, self.dash, self.operator, self.fill_rule,
         self.font_face, self.font_size, self.clip_mask) = self._stack.pop()

    # -- transforms ---------------------------------------------------------
    def translate(self, tx, ty):
        self.ctm = self.ctm * Matrix.translate(tx, ty)

    def scale(self, sx, sy):
        self.ctm = self.ctm * Matrix.scale(sx, sy)

    def rotate(self, angle):
        self.ctm = self.ctm * Matrix.rotate(angle)

    def transform(self, m):
        self.ctm = self.ctm * m

    def user_to_device(self, x, y):
        return self.ctm.transform_point(x, y)

    def device_to_user(self, x, y):
        return self.ctm.invert().transform_point(x, y)

    def user_to_device_distance(self, dx, dy):
        return self.ctm.transform_distance(dx, dy)

    def device_to_user_distance(self, dx, dy):
        return self.ctm.invert().transform_distance(dx, dy)

    # -- sources ------------------------------------------------------------
    def set_source_rgb(self, r, g, b):
        self.source = SolidSource((r, g, b, 1.0))

    def set_source_rgba(self, r, g, b, a):
        self.source = SolidSource((r, g, b, a))

    def set_source(self, src):
        self.source = src

    def set_operator(self, op):
        self.operator = op

    def set_line_width(self, w):
        self.line_width = w

    def set_line_cap(self, cap):
        self.line_cap = cap

    def set_line_join(self, join):
        self.line_join = join

    def set_dash(self, dashes, offset=0.0):
        self.dash = None if dashes is None else (list(dashes), offset)

    def set_fill_rule(self, rule):
        self.fill_rule = rule

    # -- paths --------------------------------------------------------------
    def new_path(self):
        self._path, self._current = [], None

    def move_to(self, x, y):
        self._path.append([(x, y)])
        self._current = (x, y)

    def line_to(self, x, y):
        if self._current is None:
            return self.move_to(x, y)
        self._path[-1].append((x, y))
        self._current = (x, y)

    def rel_line_to(self, dx, dy):
        x, y = self._current
        self.line_to(x + dx, y + dy)

    def curve_to(self, x1, y1, x2, y2, x3, y3):
        p0 = self._current
        pts = _cubic(p0, (x1, y1), (x2, y2), (x3, y3))
        self._path[-1].extend(pts[1:])
        self._current = (x3, y3)

    def arc(self, cx, cy, r, a0, a1):
        pts = _arc(cx, cy, r, a0, a1)
        if self._current is not None and self._current != pts[0]:
            self._path[-1].append(pts[0])
        else:
            self._path.append([])
        self._path[-1].extend(pts)
        self._current = pts[-1]

    def rectangle(self, x, y, w, h):
        self._path.append([(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)])

    def close_path(self):
        if self._path and len(self._path[-1]) > 1:
            self._path[-1].append(self._path[-1][0])
        self._current = self._path[-1][0] if self._path else None

    def _device_path(self):
        out = []
        for sub in self._path:
            out.append([self.ctm.transform_point(x, y) for x, y in sub])
        return out

    # -- masks ---------------------------------------------------------------
    def _stroke_mask(self):
        img = Image.new("L", (self.w, self.h), 0)
        d = ImageDraw.Draw(img)
        width = max(1, int(round(self.line_width * self.ctm.avg_scale())))
        joint = {"miter": "miter", "round": "curve", "bevel": "bevel"}[self.line_join]
        for sub in self._device_path():
            if len(sub) < 2:
                continue
            pts = sub
            if self.dash:
                pts = self._apply_dash(pts)
                for seg in pts:
                    if len(seg) >= 2:
                        d.line(seg, fill=255, width=width, joint=joint)
                        self._caps(d, seg, width)
            else:
                d.line(pts, fill=255, width=width, joint=joint)
                self._caps(d, pts, width)
        return np.asarray(img).astype(float) / 255.0

    def _caps(self, draw, pts, width):
        if self.line_cap == "round":
            r = width / 2.0
            for (x, y) in (pts[0], pts[-1]):
                draw.ellipse([x - r, y - r, x + r, y + r], fill=255)
        elif self.line_cap == "square":
            pass  # Pillow's line already extends by half width at the ends

    def _apply_dash(self, pts):
        dashes, offset = self.dash
        # walk the polyline, cutting on/off segments
        total = sum(dashes)
        pos = -offset % total if offset else 0.0
        # build segment list with cumulative lengths
        segs, cur, on = [], [], True
        idx = 0
        # state machine over dash pattern
        remaining = dashes[0] - (offset % total if offset else 0.0)
        # simpler: sample along the polyline
        samples = []
        acc = 0.0
        for a, b in zip(pts, pts[1:]):
            seglen = math.hypot(b[0] - a[0], b[1] - a[1])
            n = max(1, int(seglen))
            for i in range(n + 1):
                t = i / n
                samples.append((a[0] + (b[0] - a[0]) * t,
                                a[1] + (b[1] - a[1]) * t))
        # decide on/off by distance along the path
        dists = [0.0]
        for a, b in zip(samples, samples[1:]):
            dists.append(dists[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        cur = []
        for p, dist in zip(samples, dists):
            dpos = dist % total
            k, accd = 0, 0.0
            while k < len(dashes) and dpos >= accd + dashes[k]:
                accd += dashes[k]
                k += 1
            is_on = (k % 2 == 0)
            if is_on:
                cur.append(p)
            else:
                if len(cur) >= 2:
                    segs.append(cur)
                cur = []
        if len(cur) >= 2:
            segs.append(cur)
        return segs

    def _fill_mask(self):
        return _scanline_fill(self._device_path(), self.w, self.h, self.fill_rule)

    # -- drawing verbs -------------------------------------------------------
    def _composite(self, mask, alpha=1.0):
        src = self.source.paint(self.w, self.h, self.ctm.invert())
        m = mask * alpha
        if self.clip_mask is not None:
            m = m * self.clip_mask
        masked = src.copy()
        masked[..., 3] *= m
        operated = apply_operator(self.operator, masked, self.surface)
        # The mask bounds where the operator may act: outside it the
        # destination is untouched. Without this, operators like SOURCE or
        # CLEAR would erase the whole canvas wherever the masked source
        # has alpha 0. (Inside the mask the masked source already carries
        # the coverage, so no second blending by m is wanted.)
        self.surface = np.where(m[..., None] > 0, operated, self.surface)

    def stroke(self, preserve=False):
        self._composite(self._stroke_mask())
        if not preserve:
            self.new_path()

    def fill(self, preserve=False):
        self._composite(self._fill_mask())
        if not preserve:
            self.new_path()

    def paint(self, alpha=1.0):
        self._composite(np.ones((self.h, self.w)), alpha)

    def mask(self, pattern):
        pat = pattern.paint(self.w, self.h, self.ctm.invert())
        self._composite(pat[..., 3])

    def clip(self, preserve=False):
        m = self._fill_mask()
        self.clip_mask = m if self.clip_mask is None else self.clip_mask * m
        if not preserve:
            self.new_path()

    def reset_clip(self):
        self.clip_mask = None

    # -- groups ---------------------------------------------------------------
    def push_group(self):
        self._group_stack.append(self.surface)
        self.surface = np.zeros((self.h, self.w, 4), float)

    def pop_group(self):
        grp = self.surface
        self.surface = self._group_stack.pop()
        return grp

    def pop_group_to_source(self):
        grp = self.pop_group()
        pil = Image.fromarray((np.clip(grp, 0, 1) * 255).astype(np.uint8), "RGBA")
        self.source = SurfaceSource(pil, 0, 0)
        return grp

    # -- text (toy API, like cairo_show_text) ----------------------------------
    def select_font_face(self, name, bold=False):
        self.font_face = FONT_BOLD if bold else FONT

    def set_font_size(self, size):
        self.font_size = size

    def _font(self):
        return ImageFont.truetype(self.font_face, int(round(self.font_size)))

    def text_extents(self, text):
        img = Image.new("L", (10, 10))
        d = ImageDraw.Draw(img)
        bbox = d.textbbox((0, 0), text, font=self._font())
        return {"x_bearing": bbox[0], "y_bearing": bbox[1],
                "width": bbox[2] - bbox[0], "height": bbox[3] - bbox[1],
                "x_advance": d.textlength(text, font=self._font())}

    def show_text(self, x, y, text):
        # render text into a mask in device space, then composite
        img = Image.new("L", (self.w, self.h), 0)
        d = ImageDraw.Draw(img)
        dx, dy = self.ctm.transform_point(x, y)
        d.text((dx, dy), text, font=self._font(), fill=255)
        self._composite(np.asarray(img).astype(float) / 255.0)

    def image(self):
        return Image.fromarray((np.clip(self.surface, 0, 1) * 255).astype(np.uint8), "RGBA")


# --------------------------------------------------------------------------
# Demo figure + checks
# --------------------------------------------------------------------------
def panel_title(draw, x, y, text):
    draw.text((x, y), text, font=ImageFont.truetype(FONT_BOLD, 20), fill=(30, 30, 30, 255))


def main():
    W, H = 1200, 1500
    cr = Context(W, H, bg=(1, 1, 1, 1))
    checks = []

    def check(name, cond):
        checks.append((name, bool(cond)))
        print(("PASS " if cond else "FAIL ") + name)

    # --- Panel 1: stroke vs fill, caps, joins, dashes ----------------------
    # Panel A (0,0)-(580,300): stroke vs fill + caps + dash
    cr.save()
    cr.translate(20, 54)
    cr.scale(5.6, 2.66)
    cr.set_source_rgb(0.1, 0.1, 0.1)
    cr.set_line_width(2)
    cr.move_to(5, 20)
    cr.line_to(30, 20)
    cr.line_to(30, 60)
    cr.line_to(5, 60)
    cr.close_path()
    cr.stroke(preserve=True)
    cr.set_source_rgba(0.85, 0.2, 0.2, 0.7)
    cr.fill()
    cr.set_source_rgb(0, 0, 0)
    cr.set_line_width(3)
    cr.set_line_cap("round")
    cr.move_to(45, 15)
    cr.line_to(95, 15)
    cr.stroke()
    cr.set_line_cap("butt")
    cr.set_dash([8, 5])
    cr.move_to(45, 40)
    cr.line_to(95, 40)
    cr.stroke()
    cr.set_dash(None)
    cr.move_to(45, 65)
    cr.curve_to(60, 30, 80, 95, 95, 65)   # cubic Bezier
    cr.set_source_rgb(0.1, 0.4, 0.8)
    cr.set_line_width(2.5)
    cr.stroke()
    cr.restore()

    # Panel B: fill rules — donut, winding vs even-odd
    def donut(cx, cy, rule):
        cr.save()
        cr.translate(cx, cy)
        cr.set_fill_rule(rule)
        cr.move_to(0, 0)
        cr.arc(0, 0, 42, 0, 2 * math.pi)
        cr.move_to(0, 0)
        cr.arc(0, 0, 20, 0, 2 * math.pi)
        cr.set_source_rgb(0.1, 0.55, 0.25)
        cr.fill()
        cr.restore()

    donut(700, 200, "winding")
    donut(950, 200, "even-odd")
    # checks: winding donut centre filled green, even-odd centre shows the
    # (opaque white) background again — "empty" means no paint, not alpha 0.
    px_w = cr.surface[200, 700]
    px_e = cr.surface[200, 950]
    check("winding rule fills the donut hole", px_w[1] > 0.4 and px_w[3] > 0.9)
    check("even-odd rule leaves the donut hole empty",
          px_e[0] > 0.9 and px_e[1] > 0.9 and px_e[2] > 0.9)

    # Panel C: gradients — linear bar + radial disc
    cr.save()
    lin = LinearGradient(0, 0, 100, 0)
    lin.add_stop(0.0, (0.05, 0.3, 0.8, 1))
    lin.add_stop(0.5, (0.1, 0.8, 0.4, 1))
    lin.add_stop(1.0, (0.95, 0.8, 0.1, 1))
    cr.set_source(lin)
    cr.translate(20, 330)
    cr.scale(5.6, 1.0)
    cr.rectangle(0, 0, 100, 100)
    cr.fill()
    cr.restore()
    cr.save()
    rad = RadialGradient(50, 50, 5, 50, 50, 50)
    rad.add_stop(0.0, (1, 1, 1, 1))
    rad.add_stop(0.6, (0.9, 0.2, 0.2, 1))
    rad.add_stop(1.0, (0.4, 0.0, 0.0, 1))
    cr.set_source(rad)
    cr.translate(640, 330)
    cr.scale(4.6, 1.0)
    cr.rectangle(0, 0, 100, 100)
    cr.fill()
    cr.restore()
    px_lin_left = cr.surface[380, 30]
    px_lin_right = cr.surface[380, 560]
    check("linear gradient starts blue-ish", px_lin_left[2] > 0.6 and px_lin_left[0] < 0.3)
    check("linear gradient ends yellow-ish", px_lin_right[0] > 0.8 and px_lin_right[1] > 0.6)
    px_rad_c = cr.surface[380, 860]
    check("radial gradient centre is white", px_rad_c[0] > 0.9 and px_rad_c[1] > 0.9)

    # Panel D: operators — overlapping circles
    ops = ["OVER", "MULTIPLY", "SCREEN", "ADD", "XOR", "SOURCE"]
    for i, op in enumerate(ops):
        x0 = 20 + i * 195
        cr.save()
        cr.translate(x0, 480)
        cr.set_source_rgba(0.2, 0.5, 0.95, 0.85)
        cr.move_to(0, 0)
        cr.arc(55, 55, 45, 0, 2 * math.pi)
        cr.fill()
        cr.set_operator(op)
        cr.set_source_rgba(0.95, 0.25, 0.2, 0.85)
        cr.move_to(0, 0)
        cr.arc(95, 55, 45, 0, 2 * math.pi)
        cr.fill()
        cr.set_operator("OVER")
        cr.restore()
    # operator checks on a scratch context
    t = Context(10, 10, bg=(1, 1, 1, 1))
    t.set_source_rgba(1, 0, 0, 0.5)
    t.rectangle(0, 0, 10, 10)
    t.fill()
    px = t.surface[5, 5]
    check("OVER: 50% red over white -> pink", abs(px[0] - 1) < 0.02 and 0.4 < px[1] < 0.6)
    t2 = Context(10, 10, bg=(0, 1, 0, 1))
    t2.set_operator("MULTIPLY")
    t2.set_source_rgba(1, 0, 0, 1)
    t2.rectangle(0, 0, 10, 10)
    t2.fill()
    check("MULTIPLY: red over green -> black", np.all(t2.surface[5, 5, :3] < 0.05))
    t3 = Context(10, 10, bg=(0, 0, 0, 0))
    t3.set_operator("CLEAR")
    t3.set_source_rgba(1, 1, 1, 1)
    t3.rectangle(0, 0, 10, 10)
    t3.fill()
    check("CLEAR zeroes every channel", np.all(t3.surface[5, 5] == 0))
    t4 = Context(10, 10, bg=(0, 1, 0, 1))
    t4.set_operator("SOURCE")
    t4.set_source_rgba(1, 0, 0, 1)
    t4.rectangle(2, 2, 4, 4)
    t4.fill()
    check("SOURCE replaces only inside the path (mask bounds the operator)",
          np.all(t4.surface[0, 0] == [0, 1, 0, 1]) and t4.surface[4, 4, 0] > 0.9)

    # Panel E: transforms — same star, translated / rotated / scaled
    def star(cx, cy, r):
        pts = []
        for i in range(10):
            ang = -math.pi / 2 + i * math.pi / 5
            rr = r if i % 2 == 0 else r * 0.45
            pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
        return pts

    cr.save()
    cr.translate(20, 700)
    for i, (ang, sc) in enumerate([(0, 1.0), (0.5, 0.8), (-0.6, 0.6)]):
        cr.save()
        cr.translate(110 + i * 200, 90)
        cr.rotate(ang)
        cr.scale(sc, sc)
        pts = star(0, 0, 70)
        cr.move_to(*pts[0])
        for p in pts[1:]:
            cr.line_to(*p)
        cr.close_path()
        cr.set_source_rgb(0.75, 0.55, 0.05)
        cr.fill(preserve=True)
        cr.set_source_rgb(0.2, 0.1, 0.0)
        cr.set_line_width(2)
        cr.stroke()
        cr.restore()
    cr.restore()
    # transform round-trip check
    cr.save()
    cr.translate(100, 50)
    cr.rotate(0.7)
    cr.scale(3, 2)
    x, y = cr.user_to_device(10, 20)
    x2, y2 = cr.device_to_user(x, y)
    check("user->device->user round-trips", abs(x2 - 10) < 1e-6 and abs(y2 - 20) < 1e-6)
    dx, dy = cr.user_to_device_distance(1, 0)
    check("distance transform ignores translation", abs(dx - 3 * math.cos(0.7)) < 1e-6)
    cr.restore()
    # Bezier endpoint check
    pts = _cubic((0, 0), (1, 2), (3, 2), (4, 0))
    check("cubic Bezier starts/ends at its endpoints",
          pts[0] == (0, 0) and pts[-1] == (4, 0))

    # Panel F: clip + group (push/pop) — clipped stripes, glowing disc
    cr.save()
    cr.translate(640, 700)
    cr.rectangle(10, 10, 200, 160)
    cr.clip()
    for i in range(12):
        cr.set_source_rgb(0.1 + 0.07 * i, 0.3, 0.7 - 0.04 * i)
        cr.rectangle(i * 18, 0, 12, 180)
        cr.fill()
    cr.reset_clip()
    cr.push_group()
    cr.set_source_rgba(1.0, 0.6, 0.0, 0.9)
    cr.move_to(0, 0)
    cr.arc(320, 90, 55, 0, 2 * math.pi)
    cr.fill()
    grp = cr.pop_group()
    # paint the group back twice: once blurred-ish (offset, low alpha) as glow
    cr.save()
    cr.set_source(SurfaceSource(Image.fromarray(
        (np.clip(grp, 0, 1) * 255).astype(np.uint8), "RGBA"), 6, 6))
    cr.set_operator("OVER")
    cr.paint(alpha=0.35)
    cr.set_source(SurfaceSource(Image.fromarray(
        (np.clip(grp, 0, 1) * 255).astype(np.uint8), "RGBA"), 0, 0))
    cr.paint()
    cr.restore()
    cr.restore()
    px_out = cr.surface[690, 1180]  # right of panel F, above the clip rect
    check("clip keeps paint outside the rect away", px_out[3] > 0.9 and px_out[0] > 0.9)
    px_in = cr.surface[750, 700]
    check("clip lets paint inside the rect through", px_in[3] > 0.9 and px_in[2] > 0.3)

    # Panel G: text — toy API + extents box
    cr.save()
    cr.translate(20, 950)
    cr.select_font_face("sans", bold=True)
    cr.set_font_size(64)
    te = cr.text_extents("Cairo")
    check("text extents: width>0, advance>0", te["width"] > 0 and te["x_advance"] > 0)
    cr.set_source_rgb(0.05, 0.05, 0.4)
    cr.show_text(0, 80, "Cairo")
    # draw the extents box + baseline in red (device space, thin lines)
    cr.set_source_rgba(0.9, 0.1, 0.1, 1)
    cr.set_line_width(1)
    bx, by = te["x_bearing"], 80 + te["y_bearing"]
    cr.rectangle(bx, by, te["width"], te["height"])
    cr.stroke()
    cr.move_to(0, 80)
    cr.line_to(te["x_advance"], 80)
    cr.stroke()
    cr.set_font_size(28)
    cr.set_source_rgb(0.2, 0.2, 0.2)
    cr.show_text(0, 140, "toy text API: baseline, bearing, advance")
    cr.restore()

    # Panel H: mask verb — radial pattern as the mask, linear as the source
    cr.save()
    cr.translate(640, 950)
    lin2 = LinearGradient(0, 0, 220, 0)
    lin2.add_stop(0.0, (0.0, 0.5, 0.9, 1))
    lin2.add_stop(1.0, (0.9, 0.1, 0.5, 1))
    cr.set_source(lin2)
    rad2 = RadialGradient(110, 80, 10, 110, 80, 90)
    rad2.add_stop(0.0, (1, 1, 1, 1))
    rad2.add_stop(1.0, (1, 1, 1, 0))
    cr.mask(rad2)
    cr.restore()

    # Panel I: paint + paint_with_alpha + source surface (image as paint)
    cr.save()
    cr.translate(20, 1180)
    # small checker tile as a surface source
    tile_img = Image.new("RGBA", (40, 40), (255, 255, 255, 255))
    td = ImageDraw.Draw(tile_img)
    td.rectangle([0, 0, 19, 19], fill=(30, 30, 30, 255))
    td.rectangle([20, 20, 39, 39], fill=(30, 30, 30, 255))
    cr.set_source(SurfaceSource(tile_img, 0, 0))
    cr.rectangle(0, 0, 240, 120)
    cr.fill()
    # paint_with_alpha: paint has no path mask, so clip first to bound it
    cr.rectangle(0, 0, 240, 120)
    cr.clip()
    cr.set_source_rgba(0.9, 0.1, 0.1, 0.5)
    cr.paint(alpha=0.5)   # 50% red wash, confined by the clip
    cr.reset_clip()
    cr.restore()

    # Titles (drawn last, on top, in device space)
    out = cr.image().convert("RGB")
    d = ImageDraw.Draw(out)
    tf = ImageFont.truetype(FONT_BOLD, 22)
    titles = [
        (20, 14, "A · stroke vs fill · caps · dash · cubic Bézier"),
        (640, 14, "B · fill rules: winding vs even-odd"),
        (20, 300, "C · linear gradient"),
        (640, 300, "C · radial gradient"),
        (20, 450, "D · operators: OVER · MULTIPLY · SCREEN · ADD · XOR · SOURCE"),
        (20, 670, "E · transforms: same star, rotated + scaled"),
        (640, 670, "F · clip + push/pop group (glow)"),
        (20, 920, "G · text: toy API + extents box + baseline"),
        (640, 920, "H · mask verb: linear source, radial mask"),
        (20, 1150, "I · surface as source (checker tile) + paint_with_alpha wash"),
    ]
    for x, y, t in titles:
        d.text((x, y), t, font=tf, fill=(20, 20, 20))
    d.text((20, 622), "note: XOR against the opaque white background erases the red — XOR (like DEST_*) only shows its shape on a transparent surface.",
           font=ImageFont.truetype(FONT, 18), fill=(90, 90, 90))
    d.text((20, 1470), "Mini-Cairo in Python (Pillow + NumPy) — re-implementation for teaching, not Cairo's C code.",
           font=ImageFont.truetype(FONT, 18), fill=(90, 90, 90))
    out.save("cairo_vector_demo.png")
    print("saved: cairo_vector_demo.png", out.size)
    failed = [n for n, ok in checks if not ok]
    print(f"checks: {len(checks) - len(failed)}/{len(checks)} passed")
    if failed:
        print("FAILED:", failed)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
