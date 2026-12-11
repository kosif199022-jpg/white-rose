"""One JSON document for a whole drawing: paper, layers, and a list of operations per layer.

    {"width": 800, "height": 600, "seed": 1,
     "paper": {"preset": "cold_press", "color": [246, 242, 232]},      # or "background": [r,g,b]
     "layers": [
       {"name": "sketch", "opacity": 0.8, "blend": "multiply", "ops": [
          {"op": "stroke", "brush": "pencil_2b", "points": [[x,y],...], "pressure": [..],
           "color": [40,40,40], "size": 2, "stabilize": 0.5, "snap_shape": true,
           "symmetry": {"mode": "radial", "center": [400,300], "count": 8}},
          {"op": "shape", "kind": "circle", "center": [400,300], "radius": 120, "brush": "ink_pen"},
          {"op": "fill", "at": [400,300], "color": [200,60,60], "tolerance": 30, "gap": 2},
          {"op": "gradient", "start": [0,0], "end": [0,600], "colors": [[..],[..]]},
          {"op": "hatch", "polygon": [[..],..], "value": 0.5, "angle": 45},
          {"op": "guides", "kind": "thirds"},
          {"op": "svg", "data": "<svg ...>", "brush": "ink_pen", "fit": true},
          {"op": "wash", "points": [[..],..], "radius": 20, "pigment": "french_ultramarine"}
       ]}]}

`render(doc)` returns the layers and the flattened image; `export(doc, fmt)` gives PNG, ORA
(layered, for Krita / GIMP / MyPaint) or SVG (stroke geometry only, with pressure widths).
Everything is bounded (canvas, operation and point counts) and deterministic for a seed.
"""
from __future__ import annotations

import io
import math

import numpy as np
from PIL import Image, ImageDraw

from . import book_tools, brushes, fill as fill_mod, layers as layers_mod, smart, vector

MAX_SIDE, MAX_PIXELS, MAX_LAYERS, MAX_OPS, MAX_POINTS = 4096, 9_000_000, 32, 4000, 400_000
OPS = ("stroke", "shape", "fill", "gradient", "hatch", "guides", "svg", "wash", "clear")
SHAPES = ("line", "rectangle", "circle", "ellipse", "polygon", "star", "arc")


def _int(v, lo, hi, name):
    if type(v) is not int or not lo <= v <= hi:
        raise ValueError(f"{name} must be an integer in {lo}..{hi}")
    return v


def _color(v, name="color"):
    if (not isinstance(v, (list, tuple)) or len(v) != 3
            or any(type(c) is not int or not 0 <= c <= 255 for c in v)):
        raise ValueError(f"{name} must be three integers in [0,255]")
    return tuple(v)


def _num(v, lo, hi, name):
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or not lo <= v <= hi:
        raise ValueError(f"{name} must be a number in [{lo}, {hi}]")
    return float(v)


def shape_points(op):
    """Polyline of a geometric shape op."""
    kind = op.get("kind")
    if kind not in SHAPES:
        raise ValueError(f"shape kind must be one of {SHAPES}")
    if kind in ("line", "polygon"):
        pts = np.asarray(op.get("points"), np.float64)
        if pts.ndim != 2 or pts.shape[1] != 2 or len(pts) < 2:
            raise ValueError("shape points must be XY pairs")
        return np.r_[pts, pts[:1]] if kind == "polygon" and not np.allclose(pts[0], pts[-1]) else pts
    if kind == "rectangle":
        x, y, w, h = (_num(op.get(k), -1e5, 1e5, k) for k in ("x", "y", "width", "height"))
        rot = math.radians(_num(op.get("rotation", 0.0), -360, 360, "rotation"))
        c = np.array([x + w / 2, y + h / 2])
        base = np.array([[-w / 2, -h / 2], [w / 2, -h / 2], [w / 2, h / 2], [-w / 2, h / 2], [-w / 2, -h / 2]])
        R = np.array([[math.cos(rot), math.sin(rot)], [-math.sin(rot), math.cos(rot)]])
        return base @ R + c
    c = np.asarray(op.get("center"), np.float64)
    if c.shape != (2,):
        raise ValueError("shape center must be an XY pair")
    if kind in ("circle", "ellipse", "arc"):
        rx = _num(op.get("radius", op.get("rx")), 0.5, 1e5, "radius")
        ry = _num(op.get("ry", rx), 0.5, 1e5, "ry") if kind == "ellipse" else rx
        a0 = math.radians(_num(op.get("start", 0.0), -720, 720, "start")) if kind == "arc" else 0.0
        a1 = math.radians(_num(op.get("end", 360.0), -720, 720, "end")) if kind == "arc" else 2 * math.pi
        rot = math.radians(_num(op.get("rotation", 0.0), -360, 360, "rotation"))
        n = int(max(24, min(720, abs(a1 - a0) * max(rx, ry) / 3)))
        t = np.linspace(a0, a1, n + 1)
        x, y = rx * np.cos(t), ry * np.sin(t)
        return np.c_[c[0] + x * math.cos(rot) - y * math.sin(rot), c[1] + x * math.sin(rot) + y * math.cos(rot)]
    n = _int(op.get("points_count", 5), 3, 64, "points_count")                       # star
    ro = _num(op.get("radius"), 0.5, 1e5, "radius")
    ri = _num(op.get("inner", ro * 0.45), 0.1, 1e5, "inner")
    t = -math.pi / 2 + np.arange(2 * n + 1) * math.pi / n
    r = np.where(np.arange(2 * n + 1) % 2 == 0, ro, ri)
    return np.c_[c[0] + r * np.cos(t), c[1] + r * np.sin(t)]


def _split_corners(pts, min_angle=35.0):
    """Split a polyline at sharp corners so the smooth pen curve does not round them."""
    p = np.asarray(pts, np.float64)
    if len(p) < 3:
        return [p]
    d = np.diff(p, axis=0)
    ang = np.arctan2(d[:, 1], d[:, 0])
    turn = np.abs((np.diff(ang) + math.pi) % (2 * math.pi) - math.pi)
    cuts = [0] + [i + 1 for i in np.nonzero(turn > math.radians(min_angle))[0]] + [len(p) - 1]
    return [p[a:b + 1] for a, b in zip(cuts, cuts[1:]) if b > a]


class Canvas:
    """Render state for one document."""

    def __init__(self, doc):
        if not isinstance(doc, dict):
            raise ValueError("document must be an object")
        unknown = set(doc) - {"version", "width", "height", "seed", "paper", "background", "layers"}
        if unknown:
            raise ValueError(f"unknown document fields: {sorted(unknown)}")
        self.w = _int(doc.get("width"), 8, MAX_SIDE, "width")
        self.h = _int(doc.get("height"), 8, MAX_SIDE, "height")
        if self.w * self.h > MAX_PIXELS:
            raise ValueError("canvas larger than 9 megapixels")
        self.seed = _int(doc.get("seed", 0), 0, 2 ** 31 - 1, "seed")
        paper = doc.get("paper")
        self.paper = None
        if paper is not None:
            from .. import paper as paper_mod
            if not isinstance(paper, dict) or set(paper) - {"preset", "color", "seed", "relief"}:
                raise ValueError("paper must be an object with preset, color, seed, relief")
            preset = paper.get("preset", "cold_press")
            if preset not in paper_mod.PRESETS:
                raise ValueError(f"unknown paper preset; known: {sorted(paper_mod.PRESETS)}")
            self.paper = paper_mod.make_paper(self.w, self.h, preset, _int(paper.get("seed", self.seed), 0, 2 ** 31 - 1, "paper seed"))
            base = _color(paper.get("color", [246, 242, 232]), "paper color")
            self.background = paper_mod.shade(self.paper, strength=_num(paper.get("relief", 0.12), 0, 1, "relief"), base=base)
            self.base_color = base
        else:
            self.base_color = _color(doc.get("background", [255, 255, 255]), "background")
            self.background = self.base_color
        self.texture = brushes.tooth(self.w, self.h, self.seed, None if self.paper is None else self.paper["height"])
        specs = doc.get("layers")
        if not isinstance(specs, list) or not 1 <= len(specs) <= MAX_LAYERS:
            raise ValueError(f"layers must be a list of 1..{MAX_LAYERS}")
        self.layers, self.vector, self.stats = [], [], dict(ops=0, strokes=0, dabs=0, points=0)
        self.n_ops = 0
        for i, spec in enumerate(specs):
            if not isinstance(spec, dict) or set(spec) - {"name", "opacity", "blend", "visible", "ops"}:
                raise ValueError("layer must be an object with name, opacity, blend, visible, ops")
            blend = spec.get("blend", "normal")
            if blend not in layers_mod.BLEND:
                raise ValueError(f"unknown blend; known: {sorted(layers_mod.BLEND)}")
            layer = dict(name=str(spec.get("name", f"layer {i + 1}"))[:80], pixels=brushes.new_layer(self.w, self.h),
                         opacity=_num(spec.get("opacity", 1.0), 0, 1, "opacity"), blend=blend,
                         visible=bool(spec.get("visible", True)))
            self.layers.append(layer)
            ops = spec.get("ops", [])
            if not isinstance(ops, list):
                raise ValueError("ops must be a list")
            for op in ops:
                self.n_ops += 1
                if self.n_ops > MAX_OPS:
                    raise ValueError(f"more than {MAX_OPS} operations")
                if not isinstance(op, dict) or op.get("op") not in OPS:
                    raise ValueError(f"each op needs \"op\" in {OPS}")
                getattr(self, "_op_" + op["op"])(layer, op)
        self.stats["ops"] = self.n_ops

    # ---- helpers
    def _count(self, n):
        self.stats["points"] += int(n)
        if self.stats["points"] > MAX_POINTS:
            raise ValueError(f"more than {MAX_POINTS} points in the document")

    def _draw(self, layer, pts, op, pressure=None):
        """One polyline with the op's brush; applies symmetry; records vector geometry."""
        name = op.get("brush", "ink_pen")
        over = op.get("brush_options") or {}
        if not isinstance(over, dict):
            raise ValueError("brush_options must be an object")
        b = brushes.brush(name, **over)
        if "size" in op:
            b["radius"] = _num(op["size"], 0.2, 400, "size")
        color = _color(op.get("color", [20, 20, 20]))
        opacity = None if "opacity" not in op else _num(op["opacity"], 0, 1, "opacity")
        spec = {k: b[k] for k in brushes.DEFAULT}
        spec["name"] = name
        copies = [np.asarray(pts, np.float64)]
        sym = op.get("symmetry")
        if sym is not None:
            if not isinstance(sym, dict) or set(sym) - {"mode", "center", "count"}:
                raise ValueError("symmetry must be an object with mode, center, count")
            copies = smart.symmetry(pts, sym.get("mode", "mirror_x"), sym.get("center", (self.w / 2, self.h / 2)),
                                    sym.get("count", 6))
        for c in copies:
            self._count(len(c))
            r = brushes.stamp_stroke(layer["pixels"], c, color, spec, pressure=pressure, opacity=opacity,
                                     seed=self.seed + self.stats["strokes"], texture=self.texture)
            self.stats["strokes"] += 1
            self.stats["dabs"] += r["dabs"]
            if b["mode"] == "paint" and len(c) > 1:
                pr = np.ones(len(c)) if pressure is None else np.broadcast_to(np.asarray(pressure, np.float64), (len(c),))
                widths = 2 * b["radius"] * b["aspect"] ** 0.5 * (1 - b["size_pressure"] * (1 - pr))
                self.vector.append(dict(points=np.round(c, 2).tolist(), widths=np.round(widths, 2).tolist(), color=color,
                                        opacity=round(b["opacity"] if opacity is None else opacity, 3)))

    # ---- operations
    def _op_stroke(self, layer, op):
        pts, pr = brushes.clean_points(op.get("points"), op.get("pressure"))
        if op.get("stabilize"):
            if pr is not None:
                raise ValueError("stabilize cannot be combined with per-point pressure")
            pts = smart.stabilize(pts, _num(op["stabilize"], 0, 1, "stabilize"), op.get("stabilize_mode", "string"))
        if op.get("snap_shape") and len(pts) >= 2:
            found = smart.recognize(pts)
            if found["kind"] != "freehand":
                for part in _split_corners(found["points"]):
                    self._draw(layer, part, op)
                return
        if pr is None and op.get("simulate_pressure", False) and len(pts) > 2:
            pr = smart.simulate_pressure(pts)
        self._draw(layer, pts, op, pr)

    def _op_shape(self, layer, op):
        pts = shape_points(op)
        if op.get("fill") is not None:
            col = np.asarray(_color(op["fill"], "fill"), np.float32) / 255.0
            mask = Image.new("L", (self.w * 2, self.h * 2), 0)
            ImageDraw.Draw(mask).polygon([(float(x) * 2, float(y) * 2) for x, y in pts], fill=255)
            cov = np.asarray(mask.resize((self.w, self.h), Image.Resampling.BOX), np.float32) / 255.0
            brushes.composite(layer["pixels"], col, cov * _num(op.get("fill_opacity", 1.0), 0, 1, "fill_opacity"))
        if op.get("outline", True):
            for part in _split_corners(pts):
                self._draw(layer, part, op)

    def _op_fill(self, layer, op):
        at = op.get("at")
        if not isinstance(at, (list, tuple)) or len(at) != 2:
            raise ValueError("fill needs \"at\": [x, y]")
        sample = op.get("sample", "all")
        if sample == "all":                      # see the lines of every layer drawn so far
            img = layers_mod.flatten(self.layers, self.base_color)
        elif sample == "layer":
            img = layers_mod.to_rgba8(layer["pixels"])
        else:
            raise ValueError("fill sample must be all or layer")
        mask = fill_mod.flood_mask(img, at, _num(op.get("tolerance", 32), 0, 442, "tolerance"),
                                   _int(op.get("gap", 0), 0, 32, "gap"), _int(op.get("grow", 1), 0, 32, "grow"))
        col = np.asarray(_color(op.get("color", [200, 60, 60])), np.float32) / 255.0
        cov = mask.astype(np.float32) * _num(op.get("opacity", 1.0), 0, 1, "opacity")
        under = op.get("under", sample == "all")
        if under:                                # keep what is already on this layer on top of the fill
            px = layer["pixels"]
            a0 = px[..., 3:4].copy()
            c0 = px[..., :3].copy()
            a1 = a0 + cov[..., None] * (1 - a0)
            px[..., :3] = np.where(a1 > 1e-6, (c0 * a0 + col * cov[..., None] * (1 - a0)) / np.maximum(a1, 1e-6), c0)
            px[..., 3:4] = a1
        else:
            brushes.composite(layer["pixels"], col, cov)
        self.stats["filled_pixels"] = self.stats.get("filled_pixels", 0) + int(mask.sum())

    def _op_gradient(self, layer, op):
        g = fill_mod.gradient(self.w, self.h, op.get("start", (0, 0)), op.get("end", (0, self.h)),
                              op.get("colors"), op.get("kind", "linear"))
        a = g[..., 3] * _num(op.get("opacity", 1.0), 0, 1, "opacity")
        px = layer["pixels"]
        a0 = px[..., 3:4]
        a1 = a[..., None] + a0 * (1 - a[..., None])
        px[..., :3] = np.where(a1 > 1e-6, (g[..., :3] * a[..., None] + px[..., :3] * a0 * (1 - a[..., None])) / np.maximum(a1, 1e-6), px[..., :3])
        px[..., 3:4] = a1

    def _op_hatch(self, layer, op):
        res = book_tools.hatch(op.get("polygon"), _num(op.get("value", 0.5), 0, 1, "value"),
                               _num(op.get("angle", 45.0), -360, 360, "angle"),
                               _num(op.get("pen_width", 1.6), 0.2, 64, "pen_width"), bool(op.get("cross", False)),
                               _num(op.get("wobble", 0.6), 0, 8, "wobble"), self.seed + self.n_ops)
        if len(res["lines"]) > 20000:
            raise ValueError("hatch produces too many lines")
        o = dict(op, brush=op.get("brush", "fineliner"), size=res["width"] / 2)
        o.pop("symmetry", None)
        for line in res["lines"]:
            self._draw(layer, line, o)

    def _op_guides(self, layer, op):
        kind = op.get("kind", "thirds")
        if kind in ("halves", "thirds", "quarters"):
            lines = book_tools.screen_divisions(self.w, self.h, {"halves": 2, "thirds": 3, "quarters": 4}[kind])["lines"]
        elif kind == "perspective":
            lines = book_tools.perspective_grid(self.w, self.h, _num(op.get("horizon", self.h / 2), -1e5, 1e5, "horizon"),
                                                [_num(v, -1e6, 1e6, "vanishing point") for v in op.get("vanishing_points", [self.w / 2])],
                                                _int(op.get("rays", 12), 2, 64, "rays"), _int(op.get("verticals", 0), 0, 64, "verticals"))
        elif kind == "copperplate":
            g = book_tools.copperplate_guides(self.w, self.h, _num(op.get("x_height", 24.0), 4, 400, "x_height"),
                                              _num(op.get("slant", 55.0), 30, 90, "slant"))
            lines = g["lines"] + g["slant_lines"]
        else:
            raise ValueError("guides kind must be halves, thirds, quarters, perspective or copperplate")
        o = dict(brush="fineliner", size=_num(op.get("size", 0.6), 0.2, 20, "size"),
                 color=op.get("color", [70, 130, 200]), opacity=_num(op.get("opacity", 0.55), 0, 1, "opacity"))
        for line in lines:
            self._draw(layer, line, o)

    def _op_svg(self, layer, op):
        data = op.get("data")
        if not isinstance(data, str):
            raise ValueError("svg op needs \"data\": the SVG text")
        art = vector.read_svg(data, _num(op.get("tolerance", 0.5), 0.05, 10, "tolerance"))
        sx = sy = 1.0
        ox = oy = 0.0
        if op.get("fit", True) and art["width"] > 0 and art["height"] > 0:
            sx = sy = min(self.w / art["width"], self.h / art["height"])
            ox, oy = (self.w - art["width"] * sx) / 2, (self.h - art["height"] * sy) / 2
        for path in art["paths"]:
            pts = np.asarray(path["points"]) * (sx, sy) + (ox, oy)
            if path["fill"] is not None and path["closed"] and op.get("fills", True):
                col = np.asarray(path["fill"], np.float32) / 255.0
                mask = Image.new("L", (self.w, self.h), 0)
                ImageDraw.Draw(mask).polygon([(float(x), float(y)) for x, y in pts], fill=255)
                brushes.composite(layer["pixels"], col, np.asarray(mask, np.float32) / 255.0)
            if path["stroke"] is not None or path["fill"] is None or not path["closed"]:
                o = dict(brush=op.get("brush", "ink_pen"), color=list(op.get("color") or path["stroke"] or (20, 20, 20)),
                         size=op.get("size", max(0.4, path["width"] * sx / 2)))
                if "brush_options" in op:
                    o["brush_options"] = op["brush_options"]
                for part in _split_corners(smart.simplify(pts, 0.25)):
                    if len(part) > 4000:
                        part = smart.resample(part, n=4000)
                    self._draw(layer, part, o)

    def _op_wash(self, layer, op):
        """Wet watercolour wash (media.py: diffusion, edge darkening, granulation, Kubelka-Munk)."""
        from .. import media, paper as paper_mod
        sheet = self.paper or paper_mod.make_paper(self.w, self.h, "cold_press", self.seed)
        pts, _ = brushes.clean_points(op.get("points"))
        self._count(len(pts))
        pigment = op.get("pigment", "french_ultramarine")
        if pigment not in media.PIGMENTS:
            raise ValueError(f"unknown pigment; known: {sorted(media.PIGMENTS)}")
        radius = _num(op.get("radius", 18), 1, 400, "radius")
        steps = _int(op.get("steps", 80), 1, 400, "steps")
        # simulate only a window around the stroke (the wash cannot creep further than this)
        m = int(radius + steps * 0.6 + 12)
        x0, y0 = max(0, int(pts[:, 0].min()) - m), max(0, int(pts[:, 1].min()) - m)
        x1, y1 = min(self.w, int(pts[:, 0].max()) + m + 1), min(self.h, int(pts[:, 1].max()) + m + 1)
        if x1 - x0 < 4 or y1 - y0 < 4:
            return
        win = {k: (v[y0:y1, x0:x1] if isinstance(v, np.ndarray) else v) for k, v in sheet.items()}
        st = media.State(win)
        st.stroke((pts - (x0, y0)).tolist(), radius, pigment,
                  _num(op.get("amount", 0.6), 0.01, 4, "amount"), _num(op.get("water", 1.0), 0.05, 2, "water"))
        st.run(steps).dry()
        # transmittance of the pigment layer over pure white, turned into straight RGBA
        with np.errstate(invalid="ignore", divide="ignore"):
            T = st.render(paper_rgb=(255, 255, 255)).astype(np.float32) / 255.0
        T = np.where(st.thickness()[..., None] > 1e-6, T / (0.94 + 0.06 * win["height"][..., None]), 1.0)
        T = np.clip(T, 0, 1)
        a = 1.0 - T.min(-1, keepdims=True)
        rgb = np.where(a > 1e-4, (T - (1 - a)) / np.maximum(a, 1e-4), 0.0)
        px = layer["pixels"][y0:y1, x0:x1]
        a0 = px[..., 3:4]
        a1 = a + a0 * (1 - a)
        px[..., :3] = np.where(a1 > 1e-6, (rgb * a + px[..., :3] * a0 * (1 - a)) / np.maximum(a1, 1e-6), px[..., :3])
        px[..., 3:4] = a1

    def _op_clear(self, layer, op):
        layer["pixels"][:] = 0

    # ---- output
    def image(self):
        return layers_mod.flatten(self.layers, self.background)


def render(doc):
    """dict(image=HxWx3 uint8, layers=[...], stats, canvas)."""
    c = Canvas(doc)
    return dict(image=c.image(), layers=c.layers, stats=c.stats, canvas=c)


def export(doc, fmt="png"):
    """Document -> bytes in "png", "ora" or "svg"."""
    if fmt not in ("png", "ora", "svg"):
        raise ValueError("format must be png, ora or svg")
    c = Canvas(doc)
    if fmt == "png":
        out = io.BytesIO()
        Image.fromarray(c.image()).save(out, format="PNG")
        return out.getvalue()
    if fmt == "ora":
        return layers_mod.ora_bytes(c.layers, c.background)
    return vector.write_svg(c.vector, c.w, c.h, c.base_color).encode("utf-8")


def sample():
    """A small original document that uses most operations."""
    cx, cy = 320, 330
    petal = [[cx, cy - 30], [cx - 34, cy - 92], [cx, cy - 150], [cx + 34, cy - 92], [cx, cy - 30]]
    return {"version": 1, "width": 640, "height": 640, "seed": 7, "paper": {"preset": "cold_press"},
            "layers": [
                {"name": "wash", "blend": "multiply", "ops": [
                    {"op": "wash", "points": [[250, 300], [330, 250], [400, 320], [330, 400], [262, 360]],
                     "radius": 78, "pigment": "quinacridone_rose", "amount": 0.45, "steps": 50},
                    {"op": "wash", "points": [[120, 520], [520, 505]], "radius": 26,
                     "pigment": "french_ultramarine", "amount": 0.5, "steps": 40}]},
                {"name": "guides", "opacity": 0.5, "ops": [{"op": "guides", "kind": "thirds"}]},
                {"name": "pencil", "ops": [
                    {"op": "shape", "kind": "circle", "center": [cx, cy], "radius": 150, "brush": "pencil_2b",
                     "color": [90, 90, 96]}]},
                {"name": "ink", "ops": [
                    {"op": "stroke", "brush": "ink_pen", "points": petal, "pressure": [0.3, 0.9, 0.5, 0.9, 0.3],
                     "color": [60, 16, 32], "symmetry": {"mode": "radial", "center": [cx, cy], "count": 8}},
                    {"op": "shape", "kind": "circle", "center": [cx, cy], "radius": 28, "brush": "ink_pen",
                     "color": [60, 16, 32], "fill": [224, 170, 60]},
                    {"op": "hatch", "polygon": [[70, 560], [570, 560], [570, 600], [70, 600]], "value": 0.4,
                     "angle": 60, "color": [60, 16, 32]}]},
            ]}
