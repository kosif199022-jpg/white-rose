#!/usr/bin/env python3
"""
Fabric.js ideas, re-implemented from scratch in Python for the Living Pen.

Own code — NOT copied from fabric.js. It models the IDEAS read in the
Fabric.js lesson (object model, 6-element affine matrices, groups,
viewport transform, render pipeline with visibility guards + caching,
SVG import/export, JSON round-trip via a type registry, controls,
events) in a small, testable form.

Run:  python3 fabricjs_demo.py
Produces: fabricjs-demo.png (800x600) next to this file, if Pillow is
available; the assertions and printed checks run regardless.
"""
import math
import re
import json
import os

# ---------------------------------------------------------------- matrices
# A 2D affine matrix is [a, b, c, d, e, f]:
#   x' = a*x + c*y + e
#   y' = b*x + d*y + f

def mat_identity():
    return [1.0, 0.0, 0.0, 1.0, 0.0, 0.0]

def mat_multiply(m, n):
    """Return m * n (apply n first, then m)."""
    a1, b1, c1, d1, e1, f1 = m
    a2, b2, c2, d2, e2, f2 = n
    return [
        a1 * a2 + c1 * b2,
        b1 * a2 + d1 * b2,
        a1 * c2 + c1 * d2,
        b1 * c2 + d1 * d2,
        a1 * e2 + c1 * f2 + e1,
        b1 * e2 + d1 * f2 + f1,
    ]

def mat_apply(m, x, y):
    a, b, c, d, e, f = m
    return (a * x + c * y + e, b * x + d * y + f)

def mat_translate(tx, ty):
    return [1.0, 0.0, 0.0, 1.0, tx, ty]

def mat_scale(sx, sy):
    return [sx, 0.0, 0.0, sy, 0.0, 0.0]

def mat_rotate_deg(angle_deg):
    r = math.radians(angle_deg)
    cos, sin = math.cos(r), math.sin(r)
    return [cos, sin, -sin, cos, 0.0, 0.0]

def mat_skew(skew_x_deg, skew_y_deg):
    return [1.0, math.tan(math.radians(skew_y_deg)),
            math.tan(math.radians(skew_x_deg)), 1.0, 0.0, 0.0]

# ---------------------------------------------------------------- events
class Observable:
    """on/off/fire — the Fabric.js CommonMethods event idea."""

    def __init__(self):
        self._listeners = {}

    def on(self, event, fn):
        self._listeners.setdefault(event, []).append(fn)
        return self

    def off(self, event, fn=None):
        if fn is None:
            self._listeners.pop(event, None)
        else:
            lst = self._listeners.get(event, [])
            if fn in lst:
                lst.remove(fn)
        return self

    def fire(self, event, data=None):
        for fn in list(self._listeners.get(event, [])):
            fn(data or {})

# ------------------------------------------------------------- registry
CLASS_REGISTRY = {}

def register_class(cls):
    CLASS_REGISTRY[cls.type] = cls
    return cls

# ------------------------------------------------------------ objects
class FabricObject(Observable):
    """Base drawable object. Mirrors the Fabric.js shared properties."""
    type = "FabricObject"
    # properties whose change marks the object dirty (cache invalidation)
    cache_properties = ("fill", "stroke", "strokeWidth", "opacity",
                        "left", "top", "angle", "scaleX", "scaleY",
                        "width", "height", "visible")

    def __init__(self, options=None):
        super().__init__()
        o = options or {}
        self.left = o.get("left", 0.0)
        self.top = o.get("top", 0.0)
        self.originX = o.get("originX", "left")    # left | center | right
        self.originY = o.get("originY", "top")     # top | center | bottom
        self.width = o.get("width", 0.0)
        self.height = o.get("height", 0.0)
        self.scaleX = o.get("scaleX", 1.0)
        self.scaleY = o.get("scaleY", 1.0)
        self.angle = o.get("angle", 0.0)
        self.skewX = o.get("skewX", 0.0)
        self.skewY = o.get("skewY", 0.0)
        self.flipX = o.get("flipX", False)
        self.flipY = o.get("flipY", False)
        self.fill = o.get("fill", "rgb(0,0,0)")
        self.stroke = o.get("stroke", None)
        self.strokeWidth = o.get("strokeWidth", 1.0)
        self.opacity = o.get("opacity", 1.0)
        self.visible = o.get("visible", True)
        self.clipPath = o.get("clipPath", None)
        self.excludeFromExport = o.get("excludeFromExport", False)
        self.includeDefaultValues = o.get("includeDefaultValues", True)
        self.group = None          # parent group, if any
        self.dirty = True          # cache needs redraw
        self.objectCaching = True
        self.aCoords = None        # cached corner coords, via setCoords()
        self.controls = {"tl": True, "mt": True, "tr": True, "mr": True,
                         "br": True, "mb": True, "bl": True, "ml": True,
                         "mtr": True}
        self.setCoords()

    # -- property access ------------------------------------------------
    def set(self, key, value=None):
        if isinstance(key, dict):
            for k, v in key.items():
                self.set(k, v)
            return self
        setattr(self, key, value)
        if key in self.cache_properties:
            self.dirty = True
            if self.group is not None:
                self.group.dirty = True   # dirty propagates up to parent
        return self

    def get(self, key):
        return getattr(self, key)

    # -- geometry -------------------------------------------------------
    def _origin_offset(self):
        ox = {"left": 0.0, "center": 0.5, "right": 1.0}[self.originX]
        oy = {"top": 0.0, "center": 0.5, "bottom": 1.0}[self.originY]
        return ox, oy

    def calcOwnMatrix(self):
        """Own transform only (no parent group)."""
        ox, oy = self._origin_offset()
        # translate so the origin point sits at (left, top), then rotate /
        # skew / scale / flip around that origin, then shift back by the
        # origin offset inside the local box.
        sx = self.scaleX * (-1.0 if self.flipX else 1.0)
        sy = self.scaleY * (-1.0 if self.flipY else 1.0)
        m = mat_translate(self.left, self.top)
        m = mat_multiply(m, mat_rotate_deg(self.angle))
        m = mat_multiply(m, mat_skew(self.skewX, self.skewY))
        m = mat_multiply(m, mat_scale(sx, sy))
        m = mat_multiply(m, mat_translate(-ox * self.width,
                                          -oy * self.height))
        return m

    def calcTransformMatrix(self):
        """Full matrix including parent group transforms."""
        m = self.calcOwnMatrix()
        if self.group is not None:
            m = mat_multiply(self.group.calcTransformMatrix(), m)
        return m

    def setCoords(self):
        """Recompute and cache the four corner coords (aCoords)."""
        m = self.calcTransformMatrix()
        w, h = self.width, self.height
        self.aCoords = {
            "tl": mat_apply(m, 0, 0),
            "tr": mat_apply(m, w, 0),
            "br": mat_apply(m, w, h),
            "bl": mat_apply(m, 0, h),
        }
        return self

    def getCoords(self):
        return [self.aCoords[k] for k in ("tl", "tr", "br", "bl")]

    def getBoundingRect(self):
        pts = self.getCoords()
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        return {"left": min(xs), "top": min(ys),
                "width": max(xs) - min(xs), "height": max(ys) - min(ys)}

    def containsPoint(self, x, y):
        """Point-in-polygon test against the true (possibly rotated) quad."""
        pts = self.getCoords()
        inside = False
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 > y) != (y2 > y):
                xi = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
                if x > xi:
                    inside = not inside
        return inside

    def isOnScreen(self, viewport):
        """viewport = (left, top, right, bottom) in scene coords."""
        r = self.getBoundingRect()
        return not (r["left"] + r["width"] < viewport[0]
                    or r["left"] > viewport[2]
                    or r["top"] + r["height"] < viewport[1]
                    or r["top"] > viewport[3])

    def isNotVisible(self):
        return (not self.visible or self.opacity == 0
                or (self.width == 0 and self.height == 0
                    and self.strokeWidth == 0))

    def getObjectScaling(self):
        m = self.calcTransformMatrix()
        return {"x": math.hypot(m[0], m[1]), "y": math.hypot(m[2], m[3])}

    def getObjectOpacity(self):
        op = self.opacity
        if self.group is not None:
            op *= self.group.getObjectOpacity()
        return op

    # -- rendering ------------------------------------------------------
    def render(self, ctx, viewport=None, skip_offscreen=True):
        """Per-object render entry point (visibility guards, then draw)."""
        if self.isNotVisible():
            return "skipped-invisible"
        if skip_offscreen and viewport is not None and self.group is None \
                and not self.isOnScreen(viewport):
            return "skipped-offscreen"
        if self.objectCaching and self.dirty:
            self._redraw_cache()
        self._render(ctx)
        return "drawn"

    def _redraw_cache(self):
        self.dirty = False   # in this demo the "cache" is just the flag

    def _render(self, ctx):
        raise NotImplementedError

    # -- serialization --------------------------------------------------
    def toObject(self):
        data = {"type": self.type}
        props = ("left", "top", "originX", "originY", "width", "height",
                 "scaleX", "scaleY", "angle", "skewX", "skewY", "flipX",
                 "flipY", "fill", "stroke", "strokeWidth", "opacity",
                 "visible")
        defaults = {"left": 0.0, "top": 0.0, "originX": "left",
                    "originY": "top", "scaleX": 1.0, "scaleY": 1.0,
                    "angle": 0.0, "skewX": 0.0, "skewY": 0.0,
                    "flipX": False, "flipY": False,
                    "fill": "rgb(0,0,0)", "stroke": None,
                    "strokeWidth": 1.0, "opacity": 1.0, "visible": True}
        for p in props:
            v = getattr(self, p)
            if self.includeDefaultValues or v != defaults.get(p):
                data[p] = v
        return data

    @classmethod
    def fromObject(cls, data):
        return cls(data)

    def clone(self):
        return enliven_object(self.toObject())

    # -- SVG export -----------------------------------------------------
    def _svg_common(self):
        m = self.calcOwnMatrix()
        parts = []
        if self.fill is not None:
            parts.append('fill="%s"' % self.fill)
        if self.stroke is not None:
            parts.append('stroke="%s" stroke-width="%s"'
                         % (self.stroke, self.strokeWidth))
        parts.append('opacity="%s"' % self.opacity)
        parts.append('transform="matrix(%s)"'
                     % " ".join("%g" % v for v in m))
        return " ".join(parts)

    def toSVG(self):
        raise NotImplementedError

    def dispose(self):
        self.dirty = False
        self._listeners.clear()


def enliven_object(data):
    cls = CLASS_REGISTRY[data["type"]]
    return cls.fromObject(data)


# ------------------------------------------------------------ shapes
@register_class
class Rect(FabricObject):
    type = "Rect"

    def _render(self, ctx):
        ctx["drawn"].append(("rect", self.left, self.top,
                             self.width, self.height, self.fill))

    def toSVG(self):
        return ('<rect x="0" y="0" width="%g" height="%g" %s />'
                % (self.width, self.height, self._svg_common()))


@register_class
class Circle(FabricObject):
    type = "Circle"

    def __init__(self, options=None):
        super().__init__(options)
        self.radius = (options or {}).get("radius", 0.0)
        self.width = self.height = self.radius * 2

    def _render(self, ctx):
        ctx["drawn"].append(("circle", self.left, self.top,
                             self.radius, self.fill))

    def toObject(self):
        d = super().toObject()
        d["radius"] = self.radius
        return d

    def toSVG(self):
        return ('<circle cx="%g" cy="%g" r="%g" %s />'
                % (self.radius, self.radius, self.radius,
                   self._svg_common()))


@register_class
class Path(FabricObject):
    """SVG path data, simplified: supports M/L/Z commands only."""
    type = "Path"

    def __init__(self, options=None):
        super().__init__(options)
        o = options or {}
        self.path_data = o.get("path_data", "")
        self._points = self._parse(self.path_data)
        xs = [p[0] for p in self._points] or [0.0]
        ys = [p[1] for p in self._points] or [0.0]
        self.width = max(xs) - min(xs)
        self.height = max(ys) - min(ys)

    @staticmethod
    def _parse(d):
        pts = []
        tokens = re.findall(r"[MLZmlz]|-?\d+(?:\.\d+)?", d)
        i = 0
        while i < len(tokens):
            t = tokens[i]
            if t in "MLml":
                pts.append((float(tokens[i + 1]), float(tokens[i + 2])))
                i += 3
            else:
                i += 1
        return pts

    def _render(self, ctx):
        ctx["drawn"].append(("path", self.path_data, self.fill))

    def toObject(self):
        d = super().toObject()
        d["path_data"] = self.path_data
        return d

    def toSVG(self):
        return '<path d="%s" %s />' % (self.path_data, self._svg_common())


@register_class
class Text(FabricObject):
    type = "Text"

    def __init__(self, options=None):
        super().__init__(options)
        o = options or {}
        self.text = o.get("text", "")
        self.fontSize = o.get("fontSize", 16)
        self.fontFamily = o.get("fontFamily", "sans-serif")
        self.width = len(self.text) * self.fontSize * 0.6
        self.height = self.fontSize * 1.2

    def _render(self, ctx):
        ctx["drawn"].append(("text", self.text, self.left, self.top,
                             self.fontSize))

    def toObject(self):
        d = super().toObject()
        d["text"] = self.text
        d["fontSize"] = self.fontSize
        return d

    def toSVG(self):
        return ('<text x="0" y="%g" font-size="%g" %s>%s</text>'
                % (self.fontSize, self.fontSize, self._svg_common(),
                   self.text))


@register_class
class Group(FabricObject):
    """A collection that is itself an object; recomputes its own box."""
    type = "Group"

    def __init__(self, objects=None, options=None):
        super().__init__(options)
        self._objects = []
        for obj in (objects or []):
            self.add(obj)
        self._relayout()

    def add(self, obj):
        obj.group = self
        self._objects.append(obj)
        self._relayout()
        self.dirty = True
        return self

    def remove(self, obj):
        self._objects.remove(obj)
        obj.group = None
        self._relayout()
        return self

    def getObjects(self):
        return list(self._objects)

    def _relayout(self):
        """LayoutManager idea: own box = union of children's boxes."""
        if not self._objects:
            self.width = self.height = 0.0
            return
        boxes = [o.getBoundingRect() for o in self._objects]
        left = min(b["left"] for b in boxes)
        top = min(b["top"] for b in boxes)
        right = max(b["left"] + b["width"] for b in boxes)
        bottom = max(b["top"] + b["height"] for b in boxes)
        self.width = right - left
        self.height = bottom - top
        self.setCoords()

    def _render(self, ctx):
        for obj in self._objects:
            obj.render(ctx, viewport=None, skip_offscreen=False)

    def toObject(self):
        d = super().toObject()
        d["objects"] = [o.toObject() for o in self._objects]
        return d

    @classmethod
    def fromObject(cls, data):
        children = [enliven_object(o) for o in data.get("objects", [])]
        return cls(children, data)

    def toSVG(self):
        inner = "".join(o.toSVG() for o in self._objects)
        return '<g %s>%s</g>' % (self._svg_common(), inner)


# ------------------------------------------------------------ canvas
class StaticCanvas(Observable):
    """Static (non-interactive) canvas: render scheduling + frame order."""

    def __init__(self, width=800, height=600):
        super().__init__()
        self.width = width
        self.height = height
        self._objects = []
        self.viewportTransform = mat_identity()
        self.backgroundColor = None
        self.overlayColor = None
        self.renderOnAddRemove = True
        self.skipOffscreen = True
        self.preserveObjectStacking = False
        self.activeObject = None
        self._render_requested = False
        self._render_count = 0
        self._last_frame = None

    # -- collection ----------------------------------------------------
    def add(self, *objs):
        for o in objs:
            self._objects.append(o)
        if self.renderOnAddRemove:
            self.requestRenderAll()
        return self

    def remove(self, obj):
        self._objects.remove(obj)
        if self.renderOnAddRemove:
            self.requestRenderAll()
        return self

    def getObjects(self):
        return list(self._objects)

    # -- viewport -------------------------------------------------------
    def setZoom(self, z):
        self.viewportTransform[0] = z
        self.viewportTransform[3] = z
        self.requestRenderAll()

    def getZoom(self):
        return self.viewportTransform[0]

    def absolutePan(self, x, y):
        self.viewportTransform[4] = -x
        self.viewportTransform[5] = -y
        self.requestRenderAll()

    def viewportRect(self):
        """Scene-space rectangle currently visible."""
        m = self.viewportTransform
        # inverse of a uniform scale+translate viewport matrix
        z = m[0]
        return (-m[4] / z, -m[5] / z,
                (self.width - m[4]) / z, (self.height - m[5]) / z)

    # -- rendering ------------------------------------------------------
    def requestRenderAll(self):
        """Coalesce: many requests before the next frame become one."""
        self._render_requested = True

    def cancelRequestedRender(self):
        self._render_requested = False

    def _chooseObjectsToRender(self):
        objs = list(self._objects)
        if not self.preserveObjectStacking and self.activeObject in objs:
            objs.remove(self.activeObject)
            objs.append(self.activeObject)   # active object renders last
        return objs

    def renderAll(self):
        """One full frame, in Fabric.js order."""
        self.cancelRequestedRender()
        self._render_count += 1
        ctx = {"drawn": []}
        self.fire("before:render")
        # clear (transparent) -> viewport transform -> background
        vpt = self.viewportRect()
        frame = {"background": self.backgroundColor,
                 "overlay": self.overlayColor, "drawn": []}
        for obj in self._chooseObjectsToRender():
            status = obj.render(ctx, viewport=vpt,
                                skip_offscreen=self.skipOffscreen)
            frame["drawn"].append((obj.type, status))
        self.fire("after:render")
        frame["drawn_log"] = ctx["drawn"]
        self._last_frame = frame
        return frame

    def flush(self):
        """Run the pending scheduled render, if any (simulated frame)."""
        if self._render_requested:
            return self.renderAll()
        return None

    # -- export ---------------------------------------------------------
    def toObject(self):
        return {"width": self.width, "height": self.height,
                "objects": [o.toObject() for o in self._objects
                            if not o.excludeFromExport]}

    def toJSON(self):
        return json.dumps(self.toObject())

    def toSVG(self):
        inner = "".join(o.toSVG() for o in self._objects
                        if not o.excludeFromExport)
        return ('<svg xmlns="http://www.w3.org/2000/svg" width="%g" '
                'height="%g">%s</svg>' % (self.width, self.height, inner))

    @classmethod
    def fromJSON(cls, data):
        if isinstance(data, str):
            data = json.loads(data)
        c = cls(data.get("width", 800), data.get("height", 600))
        for o in data.get("objects", []):
            c.add(enliven_object(o))
        return c

    def dispose(self):
        for o in self._objects:
            o.dispose()
        self._objects = []


# ------------------------------------------------------- SVG import
# A tiny SVG -> objects parser (own code): reads <rect>, <circle>,
# <path> and <text> elements, shared presentation attributes, and a
# reviver hook — the same shape as Fabric.js loadSVGFromString.

SVG_ELEMS = re.compile(
    r"<(rect|circle|path|text)\b([^>]*?)(?:/>|>(.*?)</\1>)",
    re.DOTALL)
ATTR = re.compile(r'([\w-]+)="([^"]*)"')

SHARED_ATTRIBUTES = ("fill", "stroke", "stroke-width", "opacity",
                     "transform")


def _parse_attrs(attr_text):
    return dict(ATTR.findall(attr_text or ""))


def parse_attributes(element_attrs, names, css_rules=None):
    """Shared attribute extraction (Fabric.js parseAttributes idea)."""
    out = {}
    for name in names:
        if name in element_attrs:
            out[name] = element_attrs[name]
    if css_rules:
        for name in names:
            if name not in out and name in css_rules:
                out[name] = css_rules[name]
    return out


def _transform_attr_to_options(transform):
    """Only translate(...) and rotate(...) are supported here."""
    opts = {}
    m = re.search(r"translate\(\s*([-\d.]+)[ ,]\s*([-\d.]+)\s*\)",
                  transform or "")
    if m:
        opts["left"] = float(m.group(1))
        opts["top"] = float(m.group(2))
    m = re.search(r"rotate\(\s*([-\d.]+)\s*\)", transform or "")
    if m:
        opts["angle"] = float(m.group(1))
    return opts


def _element_to_object(tag, attr_text, inner_text):
    attrs = _parse_attrs(attr_text)
    shared = parse_attributes(
        attrs, SHARED_ATTRIBUTES + ("x", "y", "width", "height", "r",
                                    "cx", "cy", "d", "font-size"))
    opts = {}
    if shared.get("fill"):
        opts["fill"] = shared["fill"]
    if shared.get("stroke"):
        opts["stroke"] = shared["stroke"]
    if shared.get("stroke-width"):
        opts["strokeWidth"] = float(shared["stroke-width"])
    if shared.get("opacity"):
        opts["opacity"] = float(shared["opacity"])
    opts.update(_transform_attr_to_options(shared.get("transform", "")))
    if tag == "rect":
        opts["left"] = float(shared.get("x", opts.get("left", 0)))
        opts["top"] = float(shared.get("y", opts.get("top", 0)))
        opts["width"] = float(shared.get("width", 0))
        opts["height"] = float(shared.get("height", 0))
        return Rect(opts)
    if tag == "circle":
        opts["left"] = float(shared.get("cx", 0))
        opts["top"] = float(shared.get("cy", 0))
        opts["radius"] = float(shared.get("r", 0))
        return Circle(opts)
    if tag == "path":
        opts["path_data"] = shared.get("d", "")
        return Path(opts)
    if tag == "text":
        opts["left"] = float(shared.get("x", opts.get("left", 0)))
        opts["top"] = float(shared.get("y", opts.get("top", 0)))
        opts["text"] = (inner_text or "").strip()
        if shared.get("font-size"):
            opts["fontSize"] = float(shared["font-size"])
        return Text(opts)
    return None


def load_svg_from_string(svg, reviver=None):
    """Parse an SVG document string into Fabric-like objects.

    Returns (objects, options). The reviver(element_attrs, object) hook
    runs per element, like Fabric.js's reviver (e.g. copy the id)."""
    objects = []
    width = height = 0.0
    m = re.search(r'<svg\b([^>]*)>', svg)
    if m:
        root = _parse_attrs(m.group(1))
        width = float(root.get("width", 0) or 0)
        height = float(root.get("height", 0) or 0)
    for match in SVG_ELEMS.finditer(svg):
        tag, attr_text, inner = match.groups()
        obj = _element_to_object(tag, attr_text, inner)
        if obj is None:
            continue
        if reviver is not None:
            reviver(_parse_attrs(attr_text), obj)
        objects.append(obj)
    return objects, {"width": width, "height": height}


# ------------------------------------------------------------- demo
def main():
    out = []

    # 1. Object model: a Rect is an object with shared properties.
    rect = Rect({"left": 100, "top": 100, "width": 60, "height": 70,
                 "fill": "red"})
    assert rect.type == "Rect"
    assert rect.fill == "red" and rect.opacity == 1.0
    assert rect.visible is True
    out.append("object model: Rect(left=100, top=100, 60x70, fill=red)")

    # 2. Transform matrix: rotate 90 deg maps local +x to +y.
    r = Rect({"left": 0, "top": 0, "width": 10, "height": 10,
              "angle": 90, "originX": "left", "originY": "top"})
    m = r.calcOwnMatrix()
    x, y = mat_apply(m, 10, 0)
    assert abs(x - 0) < 1e-9 and abs(y - 10) < 1e-9, (x, y)
    out.append("transform: 90deg rotation maps (10,0) -> (%.1f,%.1f)"
               % (x, y))

    # 3. Origin: center origin puts (left,top) at the box centre.
    c = Rect({"left": 50, "top": 50, "width": 20, "height": 20,
              "originX": "center", "originY": "center"})
    assert c.aCoords["tl"] == (40.0, 40.0), c.aCoords
    out.append("origin: center-origin rect at (50,50) has tl=(40,40)")

    # 4. setCoords staleness: corners only refresh on setCoords().
    s = Rect({"left": 0, "top": 0, "width": 10, "height": 10})
    s.left = 100            # direct mutation, no setCoords yet
    assert s.aCoords["tl"] == (0.0, 0.0)
    s.setCoords()
    assert s.aCoords["tl"] == (100.0, 0.0)
    out.append("setCoords: stale aCoords until setCoords() is called")

    # 5. Rotated hit test: AABB is bigger than the true polygon.
    rot = Rect({"left": 0, "top": 0, "width": 100, "height": 20,
                "angle": 45, "originX": "center", "originY": "center"})
    rot.setCoords()
    bb = rot.getBoundingRect()
    # AABB width of a 100x20 rect at 45 deg = 100*cos45 + 20*sin45
    expected = 100 * math.cos(math.radians(45)) \
        + 20 * math.sin(math.radians(45))
    assert abs(bb["width"] - expected) < 1e-9, (bb["width"], expected)
    assert rot.containsPoint(0, 0)      # centre is inside
    assert not rot.containsPoint(bb["left"] + 1, bb["top"] + 1)
    out.append("hit test: rotated rect AABB width=%.1f, corner of AABB "
               "is OUTSIDE the polygon" % bb["width"])

    # 6. Group: child transform composes with the parent's.
    child = Rect({"left": 10, "top": 0, "width": 10, "height": 10})
    grp = Group([child], {"left": 100, "top": 0})
    assert abs(child.calcTransformMatrix()[4] - 110.0) < 1e-9
    assert grp.width == 10 and grp.height == 10
    child.set("left", 20)               # dirty propagates to the group
    assert grp.dirty is True
    out.append("group: child at x=10 inside group at x=100 -> scene x=110; "
               "child edit dirties the group")

    # 7. Viewport: zoom 2x halves the visible scene rectangle.
    canvas = StaticCanvas(800, 600)
    canvas.setZoom(2)
    assert canvas.getZoom() == 2
    vpt = canvas.viewportRect()
    assert vpt == (0.0, 0.0, 400.0, 300.0), vpt
    canvas.absolutePan(100, 50)
    assert canvas.viewportRect()[0] == 50.0   # -e / zoom = 100 / 2
    out.append("viewport: zoom=2 -> visible scene 400x300; pan shifts it")

    # 8. Render scheduling coalesces: 3 requests -> 1 frame.
    canvas2 = StaticCanvas(400, 300)
    canvas2.add(Rect({"left": 10, "top": 10, "width": 50, "height": 50,
                      "fill": "blue"}))
    canvas2.requestRenderAll()
    canvas2.requestRenderAll()
    canvas2.requestRenderAll()
    canvas2.flush()
    assert canvas2._render_count == 1, canvas2._render_count
    out.append("scheduling: 3 requestRenderAll() calls -> 1 frame")

    # 9. Active object renders last unless preserveObjectStacking.
    canvas3 = StaticCanvas(400, 300)
    a = Rect({"left": 0, "top": 0, "width": 10, "height": 10})
    b = Rect({"left": 0, "top": 0, "width": 10, "height": 10})
    canvas3.add(a, b)
    canvas3.activeObject = a
    order = [o.type for o in canvas3._chooseObjectsToRender()]
    frame = canvas3.renderAll()
    assert frame["drawn"][-1][0] == "Rect" and canvas3._objects[0] is a
    canvas3.preserveObjectStacking = True
    assert canvas3._chooseObjectsToRender()[0] is a
    out.append("stacking: active object drawn last by default; "
               "preserveObjectStacking keeps natural order")

    # 10. Visibility guards: invisible and off-screen objects are skipped.
    canvas4 = StaticCanvas(200, 200)
    hidden = Rect({"left": 0, "top": 0, "width": 10, "height": 10,
                   "visible": False})
    far = Rect({"left": 5000, "top": 5000, "width": 10, "height": 10})
    near = Rect({"left": 10, "top": 10, "width": 10, "height": 10})
    canvas4.add(hidden, far, near)
    frame = canvas4.renderAll()
    statuses = dict((i, s) for i, (t, s) in enumerate(frame["drawn"]))
    assert frame["drawn"][0][1] == "skipped-invisible"
    assert frame["drawn"][1][1] == "skipped-offscreen"
    assert frame["drawn"][2][1] == "drawn"
    out.append("visibility: invisible -> skipped, off-screen -> skipped, "
               "on-screen -> drawn")

    # 11. Events fire in frame order: before:render, then after:render.
    seen = []
    canvas4.on("before:render", lambda d: seen.append("before"))
    canvas4.on("after:render", lambda d: seen.append("after"))
    canvas4.renderAll()
    assert seen == ["before", "after"], seen
    out.append("events: before:render -> after:render")

    # 12. JSON round-trip via the type registry.
    canvas5 = StaticCanvas(300, 300)
    canvas5.add(Rect({"left": 5, "top": 6, "width": 7, "height": 8,
                      "fill": "green"}),
                Circle({"left": 50, "top": 50, "radius": 12,
                        "fill": "gold"}),
                Text({"left": 10, "top": 100, "text": "hello",
                      "fontSize": 20}))
    blob = canvas5.toJSON()
    canvas6 = StaticCanvas.fromJSON(blob)
    objs = canvas6.getObjects()
    assert [o.type for o in objs] == ["Rect", "Circle", "Text"]
    assert objs[0].fill == "green" and objs[1].radius == 12
    assert objs[2].text == "hello"
    out.append("serialization: JSON round-trip restores Rect/Circle/Text "
               "with properties intact")

    # 13. SVG import: string -> objects, with a reviver copying ids.
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="200" '
           'height="100">'
           '<rect id="box" x="10" y="10" width="60" height="40" '
           'fill="red" transform="rotate(30)"/>'
           '<circle id="dot" cx="150" cy="50" r="20" fill="blue"/>'
           '<path id="tri" d="M0 0 L40 0 L20 30 Z" fill="green"/>'
           '<text id="lbl" x="10" y="90" font-size="14">hi</text>'
           '</svg>')
    ids = {}

    def reviver(attrs, obj):
        if "id" in attrs:
            ids[attrs["id"]] = obj

    objects, opts = load_svg_from_string(svg, reviver=reviver)
    assert opts == {"width": 200.0, "height": 100.0}
    assert [o.type for o in objects] == ["Rect", "Circle", "Path", "Text"]
    assert objects[0].angle == 30
    assert objects[1].radius == 20
    assert objects[2].path_data == "M0 0 L40 0 L20 30 Z"
    assert objects[3].text == "hi"
    assert ids["box"] is objects[0] and ids["dot"] is objects[1]
    out.append("SVG import: 4 elements -> Rect(angle=30)/Circle(r=20)/"
               "Path/Text; reviver copied the ids")

    # 14. SVG export round-trips back through the importer.
    canvas7 = StaticCanvas(200, 100)
    canvas7.add(objects[0], objects[1])
    exported = canvas7.toSVG()
    back, _ = load_svg_from_string(exported)
    assert [o.type for o in back] == ["Rect", "Circle"]
    assert back[0].fill == "red" and back[1].fill == "blue"
    out.append("SVG export: canvas -> <svg> -> re-import gives the same "
               "Rect + Circle")

    # 15. Controls: default 9-control set, per-object visibility.
    assert set(rect.controls) == {"tl", "mt", "tr", "mr", "br", "mb",
                                  "bl", "ml", "mtr"}
    rect.controls["mtr"] = False
    assert rect.controls["mtr"] is False
    out.append("controls: default set tl/mt/tr/mr/br/mb/bl/ml/mtr; "
               "mtr hidden per object")

    # 16. Clone is a deep copy through serialization.
    clone = rect.clone()
    assert clone is not rect and clone.fill == rect.fill
    clone.set("fill", "purple")
    assert rect.fill == "red"
    out.append("clone: deep copy via toObject/fromObject; editing the "
               "clone leaves the original alone")

    # 17. Effective scale/opacity through a group.
    inner = Rect({"left": 0, "top": 0, "width": 10, "height": 10,
                  "scaleX": 2, "opacity": 0.5})
    outer = Group([inner], {"scaleX": 3, "opacity": 0.5})
    assert inner.getObjectScaling()["x"] == 6.0
    assert abs(inner.getObjectOpacity() - 0.25) < 1e-9
    out.append("hierarchy: scale 2 inside scale 3 -> effective 6; "
               "opacity 0.5 x 0.5 -> 0.25")

    for line in out:
        print("  " + line)

    # ---- figure: draw the scene with Pillow, if available ------------
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        print("Pillow not available; no figure produced.")
        print("checks passed (%d assertions)" % len(out))
        return

    img = Image.new("RGB", (800, 600), "white")
    draw = ImageDraw.Draw(img)
    demo = StaticCanvas(800, 600)
    demo.backgroundColor = "white"
    demo.add(
        Rect({"left": 60, "top": 60, "width": 200, "height": 140,
              "fill": "#c0392b", "angle": 0}),
        Rect({"left": 320, "top": 60, "width": 200, "height": 140,
              "fill": "#2980b9", "angle": 15}),
        Circle({"left": 620, "top": 130, "radius": 70, "fill": "#f1c40f"}),
        Group([
            Rect({"left": 0, "top": 0, "width": 60, "height": 60,
                  "fill": "#27ae60"}),
            Rect({"left": 70, "top": 0, "width": 60, "height": 60,
                  "fill": "#8e44ad"}),
        ], {"left": 60, "top": 300}),
        Text({"left": 60, "top": 480, "text": "fabric ideas, own code",
              "fontSize": 28, "fill": "#222222"}),
    )
    frame = demo.renderAll()
    assert len(frame["drawn_log"]) == 6   # 2 rects + circle + group(2 children) + text

    def draw_obj(obj):
        """Draw one object with its FULL composed transform matrix."""
        m = obj.calcTransformMatrix()
        if isinstance(obj, Group):
            for child in obj.getObjects():
                draw_obj(child)
            return
        if isinstance(obj, Rect):
            pts = [mat_apply(m, 0, 0), mat_apply(m, obj.width, 0),
                   mat_apply(m, obj.width, obj.height),
                   mat_apply(m, 0, obj.height)]
            draw.polygon(pts, fill=obj.fill, outline="black")
        elif isinstance(obj, Circle):
            cx, cy = mat_apply(m, obj.radius, obj.radius)
            r = obj.radius * obj.getObjectScaling()["x"]
            draw.ellipse([cx - r, cy - r, cx + r, cy + r],
                         fill=obj.fill, outline="black")
        elif isinstance(obj, Text):
            x, y = mat_apply(m, 0, 0)
            draw.text((x, y), obj.text, fill=obj.fill)

    for obj in demo.getObjects():
        draw_obj(obj)
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "fabricjs-demo.png")
    img.save(path)
    print("figure saved: %s (800x600)" % path)
    print("checks passed (%d assertions)" % len(out))


if __name__ == "__main__":
    main()
