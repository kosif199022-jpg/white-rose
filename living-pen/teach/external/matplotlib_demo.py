#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
matplotlib_demo.py — محرك رسم بياني مصغّر، مكتوب من الصفر لهذا الدرس.

لا يحتوي على أي كود منسوخ من matplotlib: هو إعادة تنفيذ مستقلة للأفكار
التي يعلّمها matplotlib (Figure/Axes/Artist، التحويلات، المقاييس،
الـ ticks، خريطة الألوان والتطبيع، وسيلة الإيضاح، الحفظ).
يستخدم Pillow للرسم النقطي فقط (بديل مصغّر لخلفية Agg).

الاستخدام:
    python3 matplotlib_demo.py
يخرج: matplotlib-demo.png (960×720) + نتائج الفحوصات على stdout.
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "matplotlib-demo.png")

# ---------------------------------------------------------------------------
# 1) الألوان: RGBA بسيط + خريطة ألوان خطية + تطبيع (Normalize / LogNorm)
# ---------------------------------------------------------------------------

def to_rgba(color):
    """حوّل اسمًا أو hex أو ثلاثية إلى (r, g, b, a) بقيم 0..255."""
    NAMED = {
        "black": (0, 0, 0), "white": (255, 255, 255),
        "red": (214, 39, 40), "blue": (31, 119, 180),
        "green": (44, 160, 44), "orange": (255, 127, 14),
        "purple": (148, 103, 189), "grey": (127, 127, 127),
        "gold": (200, 160, 40),
    }
    if isinstance(color, str):
        if color.startswith("#"):
            h = color.lstrip("#")
            if len(h) == 6:
                return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
            raise ValueError("bad hex color: %r" % color)
        return NAMED[color.lower()] + (255,)
    if len(color) == 3:
        return tuple(color) + (255,)
    return tuple(color)


class Normalize:
    """تطبيع خطي: [vmin, vmax] -> [0, 1] (مع قصّ خارج النطاق)."""

    def __init__(self, vmin=None, vmax=None, clip=False):
        self.vmin, self.vmax, self.clip = vmin, vmax, clip

    def __call__(self, value):
        vmin, vmax = self.vmin, self.vmax
        if vmin is None or vmax is None:
            raise ValueError("Normalize needs vmin and vmax")
        if vmax == vmin:
            return 0.0
        t = (value - vmin) / (vmax - vmin)
        return max(0.0, min(1.0, t)) if self.clip else t


class LogNorm(Normalize):
    """تطبيع لوغاريتمي (أساس 10): log10(v) يُطبَّع خطيًا."""

    def __call__(self, value):
        if value <= 0:
            raise ValueError("LogNorm needs positive values")
        if self.vmin is None or self.vmax is None:
            raise ValueError("LogNorm needs vmin and vmax")
        lo, hi = math.log10(self.vmin), math.log10(self.vmax)
        t = (math.log10(value) - lo) / (hi - lo) if hi != lo else 0.0
        return max(0.0, min(1.0, t)) if self.clip else t


class LinearColormap:
    """خريطة ألوان من نقاط توقف (t, color) مع استيفاء خطي."""

    def __init__(self, name, stops):
        self.name = name
        self.stops = sorted((float(t), to_rgba(c)) for t, c in stops)

    def __call__(self, t):
        t = max(0.0, min(1.0, float(t)))
        if t <= self.stops[0][0]:
            return self.stops[0][1]
        if t >= self.stops[-1][0]:
            return self.stops[-1][1]
        for (t0, c0), (t1, c1) in zip(self.stops, self.stops[1:]):
            if t0 <= t <= t1:
                f = (t - t0) / (t1 - t0) if t1 > t0 else 0.0
                return tuple(round(a + (b - a) * f) for a, b in zip(c0, c1))
        return self.stops[-1][1]


VIRIDIS_LIKE = LinearColormap("viridis-like", [
    (0.00, "#440154"), (0.25, "#3B528B"), (0.50, "#21918C"),
    (0.75, "#5EC962"), (1.00, "#FDE725"),
])
COOLWARM_LIKE = LinearColormap("coolwarm-like", [
    (0.00, "#3B4CC0"), (0.50, "#F7F7F7"), (1.00, "#B40426"),
])

# ---------------------------------------------------------------------------
# 2) المقاييس (scales): خطي ولوغاريتمي — تحويل قيمة البيانات إلى [0, 1]
# ---------------------------------------------------------------------------

class LinearScale:
    name = "linear"

    def transform(self, v, vmin, vmax):
        return (v - vmin) / (vmax - vmin)

    def inverse(self, t, vmin, vmax):
        return vmin + t * (vmax - vmin)


class LogScale:
    name = "log"

    def transform(self, v, vmin, vmax):
        if v <= 0:
            raise ValueError("log scale needs positive data")
        return (math.log10(v) - math.log10(vmin)) / (math.log10(vmax) - math.log10(vmin))

    def inverse(self, t, vmin, vmax):
        return 10 ** (math.log10(vmin) + t * (math.log10(vmax) - math.log10(vmin)))


SCALES = {"linear": LinearScale(), "log": LogScale()}

# ---------------------------------------------------------------------------
# 3) الـ ticks: محدِّد أرقام «لطيفة» (MaxNLocator) + منسِّق عددي
# ---------------------------------------------------------------------------

def _nice_step(raw_step):
    """أقرب خطوة «لطيفة» من {1, 2, 2.5, 5, 10} × 10^k."""
    mag = 10 ** math.floor(math.log10(raw_step))
    for m in (1, 2, 2.5, 5, 10):
        if m * mag >= raw_step:
            return m * mag
    return 10 * mag


def maxn_locator(vmin, vmax, nbins=5):
    """أوجد حتى nbins من الـ ticks عند مواضع لطيفة داخل [vmin, vmax].

    يختار أصغر خطوة «لطيفة» تجعل عدد الـ ticks ≤ nbins+1 (كما يفعل
    MaxNLocator: حتى nbins من الفترات).
    """
    if vmax <= vmin:
        return [vmin]
    raw = (vmax - vmin) / nbins
    mag = 10 ** math.floor(math.log10(raw))
    for scale in (mag, mag * 10):
        for m in (1, 2, 2.5, 5, 10):
            step = m * scale
            start = math.ceil(vmin / step - 1e-9) * step
            count = int(math.floor((vmax - start) / step + 1e-9)) + 1
            if count <= nbins + 1:
                return [round(start + i * step, 10) for i in range(count)]
    step = 10 * mag
    start = math.ceil(vmin / step) * step
    ticks, t = [], start
    while t <= vmax + 1e-12:
        ticks.append(round(t, 10))
        t += step
    return ticks


def log_locator(vmin, vmax):
    """ticks للمقياس اللوغاريتمي: قوى 10 داخل [vmin, vmax]."""
    if vmin <= 0 or vmax <= 0:
        return []
    k0 = math.ceil(math.log10(vmin) - 1e-9)
    k1 = math.floor(math.log10(vmax) + 1e-9)
    return [10.0 ** k for k in range(k0, k1 + 1)]


def log_format(value):
    """منسِّق ticks لوغاريتمية: قوى 10 تُكتب أعدادًا صحيحة."""
    if value >= 1 and float(value).is_integer():
        return str(int(value))
    return scalar_format(value)


def scalar_format(value):
    """منسِّق عددي: أعداد صحيحة بلا كسور، وإلا حتى 3 أرقام معنوية."""
    if value == 0:
        return "0"
    if abs(value) >= 1000 or (0 < abs(value) < 0.001):
        return "%.2g" % value
    if float(value).is_integer():
        return str(int(value))
    return ("%.3g" % value)


# ---------------------------------------------------------------------------
# 4) الفنانون (Artists): Line2D و Scatter و Text و Legend
# ---------------------------------------------------------------------------

LINESTYLES = {"-": None, "--": [6, 4], ":": [2, 3], "-.": [8, 3, 2, 3]}


class Artist:
    def __init__(self, **props):
        self.props = props
        self.visible = True

    def draw(self, renderer):
        raise NotImplementedError


class Line2D(Artist):
    """خط يصل نقاط (x, y) مع نمط خط وعلامات."""

    def __init__(self, xs, ys, color="blue", linewidth=2, linestyle="-",
                 marker=None, markersize=6, label=None, zorder=2):
        super().__init__()
        self.xs, self.ys = list(xs), list(ys)
        self.color, self.linewidth = to_rgba(color), linewidth
        self.linestyle, self.marker = linestyle, marker
        self.markersize, self.label = markersize, label
        self.zorder = zorder

    def draw(self, renderer):
        pts = [renderer.data_to_display(x, y) for x, y in zip(self.xs, self.ys)]
        dash = LINESTYLES.get(self.linestyle)
        if len(pts) >= 2:
            if dash:
                renderer.draw_dashed_polyline(pts, self.color, self.linewidth, dash)
            else:
                renderer.draw_polyline(pts, self.color, self.linewidth)
        if self.marker:
            for px, py in pts:
                renderer.draw_marker(px, py, self.marker, self.markersize, self.color)


class Scatter(Artist):
    """نقاط ملوّنة بقيم عددية عبر خريطة ألوان وتطبيع."""

    def __init__(self, xs, ys, values, cmap=VIRIDIS_LIKE, norm=None,
                 size=7, label=None, zorder=3):
        super().__init__()
        self.xs, self.ys, self.values = list(xs), list(ys), list(values)
        self.cmap, self.norm = cmap, norm or Normalize(min(values), max(values))
        self.size, self.label = size, label
        self.zorder = zorder

    def draw(self, renderer):
        for x, y, v in zip(self.xs, self.ys, self.values):
            px, py = renderer.data_to_display(x, y)
            renderer.draw_marker(px, py, "o", self.size, self.cmap(self.norm(v)))


class Text(Artist):
    def __init__(self, x, y, text, fontsize=12, color="black",
                 ha="left", va="baseline", zorder=4):
        super().__init__()
        self.x, self.y, self.text = x, y, text
        self.fontsize, self.color = fontsize, to_rgba(color)
        self.ha, self.va = ha, va
        self.zorder = zorder

    def draw(self, renderer):
        renderer.draw_text_display(self.x, self.y, self.text,
                                   self.fontsize, self.color, self.ha, self.va)


# ---------------------------------------------------------------------------
# 5) المحور (Axes): حدود البيانات، التحويلات، الشبكة، العنوان، وسيلة الإيضاح
# ---------------------------------------------------------------------------

class Axes:
    def __init__(self, fig, rect, xscale="linear", yscale="linear"):
        self.fig, self.rect = fig, rect  # rect: (left, bottom, w, h) بكسر الشكل
        self.xscale, self.yscale = SCALES[xscale], SCALES[yscale]
        self.xlim, self.ylim = (0.0, 1.0), (0.0, 1.0)
        self.artists = []
        self.title = ""
        self.xlabel, self.ylabel = "", ""
        self.grid_on = False
        self.legend_loc = None

    # -- واجهة الرسم (على غرار ax.plot / ax.scatter) --
    def plot(self, xs, ys, **kw):
        line = Line2D(xs, ys, **kw)
        self.artists.append(line)
        self._autoscale(xs, ys)
        return line

    def scatter(self, xs, ys, values, **kw):
        sc = Scatter(xs, ys, values, **kw)
        self.artists.append(sc)
        self._autoscale(xs, ys)
        return sc

    def annotate(self, text, xy, xytext=None, fontsize=11, color="black"):
        tx, ty = xytext if xytext is not None else (xy[0], xy[1])
        t = Text(tx, ty, text, fontsize=fontsize, color=color)
        t.data_pos = xy  # السهم يشير إلى xy (نرسم خطًا بسيطًا إليه)
        self.artists.append(t)
        return t

    def legend(self, loc="upper right"):
        self.legend_loc = loc

    def set_title(self, s):
        self.title = s

    def set_xlabel(self, s):
        self.xlabel = s

    def set_ylabel(self, s):
        self.ylabel = s

    def set_xlim(self, lo, hi):
        self.xlim = (float(lo), float(hi))

    def set_ylim(self, lo, hi):
        self.ylim = (float(lo), float(hi))

    def grid(self, on=True):
        self.grid_on = on

    # -- تحجيم تلقائي من البيانات (مع هامش 5%) --
    def _autoscale(self, xs, ys):
        if self.xscale.name == "log":
            xs = [x for x in xs if x > 0]
        if self.yscale.name == "log":
            ys = [y for y in ys if y > 0]
        if not xs or not ys:
            return
        lo, hi = min(xs), max(xs)
        pad = (hi - lo) * 0.05 or 0.5
        self.xlim = (lo - pad, hi + pad)
        lo, hi = min(ys), max(ys)
        pad = (hi - lo) * 0.05 or 0.5
        self.ylim = (lo - pad, hi + pad)

    # -- التحويل: بيانات -> إحداثيات عرض (بكسل) --
    def data_to_display(self, x, y):
        l, b, w, h = self.rect
        fw, fh = self.fig.width_px, self.fig.height_px
        fx = self.xscale.transform(x, *self.xlim)
        fy = self.yscale.transform(y, *self.ylim)
        px = (l + fx * w) * fw
        py = (1.0 - (b + fy * h)) * fh  # y البكسل من الأعلى
        return px, py


# ---------------------------------------------------------------------------
# 6) الشكل (Figure): حاوية المحاور + الحفظ (PNG نقطي، وSVG متجهي مصغّر)
# ---------------------------------------------------------------------------

class Figure:
    def __init__(self, figsize=(8.0, 6.0), dpi=120, facecolor="white"):
        self.figsize, self.dpi = figsize, dpi
        self.width_px = int(figsize[0] * dpi)
        self.height_px = int(figsize[1] * dpi)
        self.facecolor = to_rgba(facecolor)
        self.axes_list = []
        self.suptitle = ""

    def add_axes(self, rect, **kw):
        ax = Axes(self, rect, **kw)
        self.axes_list.append(ax)
        return ax

    def subplots(self, nrows=1, ncols=1, **kw):
        """شبكة محاور بهوامش افتراضية (تخطيط بسيط شبيه بـ tight layout)."""
        ml, mr, mb, mt = 0.10, 0.03, 0.13, 0.10  # هوامش بكسر الشكل
        cw = (1.0 - ml - mr) / ncols
        ch = (1.0 - mb - mt) / nrows
        axes = []
        for r in range(nrows):
            for c in range(ncols):
                rect = (ml + c * cw, 1.0 - mt - (r + 1) * ch, cw * 0.94, ch * 0.92)
                axes.append(self.add_axes(rect, **kw))
        return axes[0] if len(axes) == 1 else axes

    def savefig(self, path, dpi=None, format=None):
        dpi = dpi or self.dpi
        w, h = int(self.figsize[0] * dpi), int(self.figsize[1] * dpi)
        img = Image.new("RGB", (w, h), self.facecolor[:3])
        draw = ImageDraw.Draw(img)
        renderer = _Renderer(draw, self, w, h)
        for ax in self.axes_list:
            renderer.render_axes(ax)
        if self.suptitle:
            renderer.draw_text_display_px(w // 2, 14, self.suptitle, 15,
                                          (0, 0, 0), ha="center", va="top")
        fmt = format or os.path.splitext(path)[1].lstrip(".").lower() or "png"
        if fmt == "png":
            img.save(path, format="PNG")
        elif fmt in ("jpg", "jpeg"):
            img.save(path, format="JPEG", quality=92)
        else:
            raise ValueError("unsupported format in this mini engine: %r" % fmt)
        return path


class _Renderer:
    """يرسم محورًا كاملًا على ImageDraw: إطار، شبكة، ticks، فنانون، وسيلة إيضاح."""

    def __init__(self, draw, fig, width_px, height_px):
        self.draw, self.fig = draw, fig
        self.w, self.h = width_px, height_px
        self._font_cache = {}

    def data_to_display(self, x, y):
        # تفويض إلى المحور الجاري رسمه (الفنانون لا يعرفون المحور)
        return self._ax.data_to_display(x, y)

    def font(self, size):
        if size not in self._font_cache:
            for name in ("DejaVuSans.ttf", "arial.ttf"):
                try:
                    self._font_cache[size] = ImageFont.truetype(name, size)
                    break
                except OSError:
                    continue
            else:
                self._font_cache[size] = ImageFont.load_default()
        return self._font_cache[size]

    # -- بدائيات الرسم --
    def draw_polyline(self, pts, color, width):
        self.draw.line(pts, fill=color[:3], width=width, joint="curve")

    def draw_dashed_polyline(self, pts, color, width, dash):
        on, off = dash[0], dash[1] if len(dash) > 1 else dash[0]
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            length = math.hypot(x1 - x0, y1 - y0)
            if length == 0:
                continue
            ux, uy = (x1 - x0) / length, (y1 - y0) / length
            d, drawing = 0.0, True
            while d < length:
                seg = on if drawing else off
                e = min(d + seg, length)
                if drawing:
                    self.draw.line([(x0 + ux * d, y0 + uy * d),
                                    (x0 + ux * e, y0 + uy * e)],
                                   fill=color[:3], width=width)
                d, drawing = e, not drawing

    def draw_marker(self, px, py, marker, size, color):
        r = size / 2.0
        c = color[:3]
        if marker == "o":
            self.draw.ellipse([px - r, py - r, px + r, py + r], fill=c)
        elif marker == "s":
            self.draw.rectangle([px - r, py - r, px + r, py + r], fill=c)
        elif marker == "^":
            self.draw.polygon([(px, py - r), (px + r, py + r), (px - r, py + r)], fill=c)
        elif marker == "x":
            self.draw.line([px - r, py - r, px + r, py + r], fill=c, width=2)
            self.draw.line([px - r, py + r, px + r, py - r], fill=c, width=2)

    def draw_text_display_px(self, px, py, text, size, color, ha="left", va="baseline"):
        f = self.font(size)
        bbox = self.draw.textbbox((0, 0), text, font=f)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        x = px - (tw / 2 if ha == "center" else tw if ha == "right" else 0)
        y = py - (th if va == "top" else th / 2 if va == "center" else 0)
        self.draw.text((x, y), text, font=f, fill=color[:3])

    def draw_text_display(self, x, y, text, size, color, ha, va):
        # نص داخل المحور: (x, y) بإحداثيات البيانات
        px, py = self._ax.data_to_display(x, y)
        self.draw_text_display_px(px, py, text, size, color, ha, va)

    # -- محور كامل --
    def render_axes(self, ax):
        self._ax = ax
        l, b, w, h = ax.rect
        x0, y1 = l * self.w, (1.0 - b) * self.h          # زاوية اليسار السفلى
        x1, y0 = (l + w) * self.w, (1.0 - b - h) * self.h  # زاوية اليمين العليا
        # خلفية المحور
        self.draw.rectangle([x0, y0, x1, y1], fill=(255, 255, 255))
        # الشبكة
        xticks = (log_locator(*ax.xlim) if ax.xscale.name == "log"
                  else maxn_locator(*ax.xlim))
        yticks = (log_locator(*ax.ylim) if ax.yscale.name == "log"
                  else maxn_locator(*ax.ylim))
        xfmt = log_format if ax.xscale.name == "log" else scalar_format
        yfmt = log_format if ax.yscale.name == "log" else scalar_format
        if ax.grid_on:
            for t in xticks:
                px, _ = ax.data_to_display(t, ax.ylim[0])
                self.draw.line([(px, y0), (px, y1)], fill=(220, 220, 220))
            for t in yticks:
                _, py = ax.data_to_display(ax.xlim[0], t)
                self.draw.line([(x0, py), (x1, py)], fill=(220, 220, 220))
        # الفنانون مرتبين بـ zorder
        for artist in sorted(ax.artists, key=lambda a: getattr(a, "zorder", 2)):
            artist.draw(self)
        # الإطار والـ ticks
        self.draw.rectangle([x0, y0, x1, y1], outline=(0, 0, 0), width=1)
        for t in xticks:
            px, _ = ax.data_to_display(t, ax.ylim[0])
            self.draw.line([(px, y1), (px, y1 + 5)], fill=(0, 0, 0))
            self.draw_text_display_px(px, y1 + 7, xfmt(t), 10, (0, 0, 0),
                                      ha="center", va="top")
        for t in yticks:
            _, py = ax.data_to_display(ax.xlim[0], t)
            self.draw.line([(x0 - 5, py), (x0, py)], fill=(0, 0, 0))
            self.draw_text_display_px(x0 - 8, py, yfmt(t), 10, (0, 0, 0),
                                      ha="right", va="center")
        # العنوان والتسميات
        cx = (x0 + x1) / 2
        if ax.title:
            self.draw_text_display_px(cx, y0 - 22, ax.title, 13, (0, 0, 0),
                                      ha="center", va="top")
        if ax.xlabel:
            self.draw_text_display_px(cx, y1 + 30, ax.xlabel, 12, (0, 0, 0),
                                      ha="center", va="top")
        if ax.ylabel:
            # تسمية y عمودية: نرسمها أفقية يسار المحور (تبسيط معلَن)
            self.draw_text_display_px(x0 - 52, (y0 + y1) / 2, ax.ylabel, 12,
                                      (0, 0, 0), ha="center", va="center")
        # وسيلة الإيضاح
        if ax.legend_loc:
            self._draw_legend(ax, x0, y0, x1, y1)

    def _draw_legend(self, ax, x0, y0, x1, y1):
        items = [(a.label, a) for a in ax.artists
                 if getattr(a, "label", None)]
        if not items:
            return
        f = self.font(11)
        widths = [self.draw.textbbox((0, 0), lab, font=f)[2] + 34 for lab, _ in items]
        bw, bh = max(widths) + 10, len(items) * 20 + 10
        lx = x1 - bw - 8 if "right" in ax.legend_loc else x0 + 8
        ly = y0 + 8 if "upper" in ax.legend_loc else y1 - bh - 8
        self.draw.rectangle([lx, ly, lx + bw, ly + bh], fill=(255, 255, 255),
                            outline=(120, 120, 120))
        for i, (lab, a) in enumerate(items):
            cy = ly + 10 + i * 20 + 6
            col = a.color if isinstance(a, Line2D) else (0, 0, 0)
            self.draw.line([(lx + 8, cy), (lx + 28, cy)], fill=col[:3], width=2)
            if isinstance(a, Line2D) and a.marker:
                self.draw_marker(lx + 18, cy, a.marker, 7, col)
            self.draw.text((lx + 34, ly + 10 + i * 20), lab, font=f, fill=(0, 0, 0))


# ---------------------------------------------------------------------------
# 7) العرض التوضيحي: ثلاثة محاور — خطي، لوغاريتمي، ومبعثر ملوّن
# ---------------------------------------------------------------------------

def build_demo_figure():
    fig = Figure(figsize=(8.0, 6.0), dpi=120)
    fig.suptitle = "Mini plotting engine — ideas learned from matplotlib"

    # تخطيط يدوي بلا تداخل: محور علوي عريض، ومحوران سفليان جنبًا إلى جنب
    ax1 = fig.add_axes((0.10, 0.56, 0.85, 0.32))
    ax2 = fig.add_axes((0.10, 0.13, 0.40, 0.30))
    ax3 = fig.add_axes((0.60, 0.13, 0.35, 0.30))
    xs = [i * 0.5 for i in range(21)]
    ys = [math.sin(x) for x in xs]
    ax1.plot(xs, ys, color="blue", linewidth=2, linestyle="-",
             marker="o", markersize=4, label="sin(x)")
    ax1.plot(xs, [math.cos(x) for x in xs], color="orange", linewidth=2,
             linestyle="--", label="cos(x)")
    ax1.set_title("Line plot: sin and cos (linear scale)")
    ax1.set_xlabel("x (radians)")
    ax1.set_ylabel("value")
    ax1.grid(True)
    ax1.legend("upper right")
    ax1.annotate("peak", (math.pi / 2, 1.0), (2.2, 0.9), fontsize=11)

    ax2.plot([10 ** (i / 4) for i in range(13)],
             [10 ** (i / 4) for i in range(13)],
             color="green", linewidth=2, marker="s", markersize=5,
             label="y = x")
    ax2.xscale, ax2.yscale = SCALES["log"], SCALES["log"]
    ax2.set_xlim(1, 1000)
    ax2.set_ylim(1, 1000)
    ax2.set_title("Log-log plot: y = x (log scales)")
    ax2.set_xlabel("x (log)")
    ax2.set_ylabel("y (log)")
    ax2.grid(True)
    ax2.legend("upper left")

    vals = [math.sin(i * 0.7) * math.cos(i * 0.3) for i in range(30)]
    ax3.scatter([i for i in range(30)], vals, vals, cmap=COOLWARM_LIKE,
                size=6, label="points")
    ax3.set_title("Scatter + colormap")
    ax3.grid(True)
    return fig


# ---------------------------------------------------------------------------
# 8) الفحوصات (assertions)
# ---------------------------------------------------------------------------

def run_checks():
    # -- التطبيع --
    n = Normalize(0, 10)
    assert n(0) == 0.0 and n(5) == 0.5 and n(10) == 1.0
    assert n(20) == 2.0 and Normalize(0, 10, clip=True)(20) == 1.0
    assert abs(LogNorm(1, 1000)(10) - 1 / 3) < 1e-9
    print("normalize: linear 0/5/10 -> 0.0/0.5/1.0; LogNorm(1,1000)(10)=1/3 OK")

    # -- خريطة الألوان --
    assert VIRIDIS_LIKE(0.0) == (68, 1, 84, 255)
    assert VIRIDIS_LIKE(1.0) == (253, 231, 37, 255)
    mid = VIRIDIS_LIKE(0.5)
    assert mid == (33, 145, 140, 255), mid
    assert COOLWARM_LIKE(0.5) == (247, 247, 247, 255)
    print("colormap: viridis-like ends (68,1,84)/(253,231,37), mid (33,145,140) OK")

    # -- الـ ticks اللطيفة --
    assert maxn_locator(0, 10, nbins=5) == [0, 2, 4, 6, 8, 10]
    assert maxn_locator(0, 1, nbins=5) == [0, 0.2, 0.4, 0.6, 0.8, 1.0]
    assert maxn_locator(-3.2, 7.8, nbins=4) == [-2, 0, 2, 4, 6]
    print("locator: (0,10)->[0,2,4,6,8,10]; (0,1)->0.2 steps; (-3.2,7.8)->[-2,0,2,4,6] OK")

    # -- المنسّق --
    assert scalar_format(0) == "0" and scalar_format(42) == "42"
    assert scalar_format(0.25) == "0.25" and scalar_format(12345) == "1.2e+04"
    print("formatter: 0->'0', 42->'42', 0.25->'0.25', 12345->'1.2e+04' OK")

    # -- المقاييس --
    assert abs(LogScale().transform(10, 1, 1000) - 1 / 3) < 1e-9
    assert abs(LogScale().inverse(1 / 3, 1, 1000) - 10) < 1e-6
    assert LinearScale().transform(5, 0, 10) == 0.5
    print("scales: log(10) in [1,1000] -> 1/3; inverse back to 10 OK")

    # -- التحويل بيانات -> عرض --
    fig = Figure(figsize=(8.0, 6.0), dpi=120)
    ax = fig.add_axes((0.1, 0.1, 0.8, 0.8))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    px, py = ax.data_to_display(0, 0)
    assert abs(px - 96) < 1 and abs(py - 648) < 1, (px, py)
    px, py = ax.data_to_display(10, 5)
    assert abs(px - 864) < 1 and abs(py - 72) < 1, (px, py)
    px, py = ax.data_to_display(5, 2.5)
    assert abs(px - 480) < 1 and abs(py - 360) < 1, (px, py)
    print("transform: (0,0)->(96,648); (10,5)->(864,72); centre (5,2.5)->(480,360) OK")

    # -- التحجيم التلقائي --
    ax2 = fig.add_axes((0.1, 0.1, 0.8, 0.8))
    ax2.plot([1, 2, 3], [10, 20, 30])
    assert ax2.xlim[0] < 1 and ax2.xlim[1] > 3
    assert ax2.ylim[0] < 10 and ax2.ylim[1] > 30
    print("autoscale: xlim %s ylim %s (data 1..3 / 10..30 with margin) OK"
          % (ax2.xlim, ax2.ylim))

    # -- الحفظ: PNG بالحجم المتوقع من figsize × dpi --
    fig2 = build_demo_figure()
    path = fig2.savefig(OUT)
    assert os.path.exists(path)
    img = Image.open(path)
    assert img.size == (960, 720), img.size
    assert img.size[0] * img.size[1] > 0
    print("savefig: %s size=%s mode=%s bytes=%d OK"
          % (path, img.size, img.mode, os.path.getsize(path)))
    print("checks passed")


if __name__ == "__main__":
    run_checks()
