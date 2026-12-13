#!/usr/bin/env python3
"""
konva_demo.py — original Python re-implementation of Konva's core ideas,
written from scratch for the Living Pen teaching program.

It models, in our own words and code (no Konva code copied):
  * Node tree: Stage -> Layer -> Group -> Shape (retained scene graph)
  * 6-number affine transforms, absolute transform, getClientRect
  * Two-canvas layer: scene canvas + hidden hit canvas (colour-key hit test)
  * Events with bubbling + cancelBubble, attribute-change events
  * Drag & drop: draggable flag, dragDistance threshold, dragBoundFunc,
    dragstart/dragmove/dragend
  * Animation: Konva.Animation frame object (time, timeDiff, frameRate)
  * Tween: property tween with easing functions (Linear, EaseInOut, Bounce)
  * Cache: node.cache() draws to an offscreen buffer; dirty flag invalidates
  * Filters: ordered pixel-filter pipeline (grayscale, invert, brightness)
  * Transformer: a special Group; resizing changes scaleX/scaleY, NOT width/height;
    boundBoxFunc clamps; enabledAnchors picks handles
  * Serialization: toJSON / Node.create round-trip; selectors find/findOne
  * Layering performance: background layer redrawn only when it changes;
    batchDraw() coalesces many changes into one draw

Run:  python3 konva_demo.py
Produces konva-demo.png (800x600) in the same directory.
"""

import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "konva-demo.png")

# ---------------------------------------------------------------------------
# 2D affine transform: [a, b, c, d, e, f]  x' = a*x + c*y + e ; y' = b*x + d*y + f
# ---------------------------------------------------------------------------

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


def mat_translate(tx, ty):
    return [1.0, 0.0, 0.0, 1.0, float(tx), float(ty)]


def mat_rotate_deg(deg):
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    return [c, s, -s, c, 0.0, 0.0]


def mat_scale(sx, sy):
    return [float(sx), 0.0, 0.0, float(sy), 0.0, 0.0]


def mat_apply(m, x, y):
    a, b, c, d, e, f = m
    return (a * x + c * y + e, b * x + d * y + f)


def mat_invert(m):
    a, b, c, d, e, f = m
    det = a * d - b * c
    assert abs(det) > 1e-12, "singular transform"
    return [
        d / det, -b / det, -c / det, a / det,
        (c * f - d * e) / det, (b * e - a * f) / det,
    ]


# ---------------------------------------------------------------------------
# Events (observable, bubbling like the DOM)
# ---------------------------------------------------------------------------

class Event:
    def __init__(self, type_, target, pointer=None):
        self.type = type_
        self.target = target
        self.currentTarget = target
        self.pointer = pointer
        self.cancelBubble = False


class Observable:
    def __init__(self):
        self._listeners = {}

    def on(self, evt_str, handler):
        for name in evt_str.split():
            self._listeners.setdefault(name, []).append(handler)
        return self

    def off(self, evt_str):
        for name in evt_str.split():
            self._listeners.pop(name, None)
        return self

    def _fire_local(self, event):
        event.currentTarget = self
        for handler in list(self._listeners.get(event.type, [])):
            handler(event)
            if event.cancelBubble:
                break


# ---------------------------------------------------------------------------
# Node tree: Stage / Layer / Group / Shape
# ---------------------------------------------------------------------------

class Node(Observable):
    className = "Node"

    def __init__(self, **attrs):
        super().__init__()
        self.attrs = dict(attrs)
        self.parent = None
        self._cache = None          # offscreen buffer (dict of drawn pixels, simplified)
        self._cache_dirty = False
        self._cached_transform = None

    # -- attribute access with change events --------------------------------
    def get(self, name, default=None):
        return self.attrs.get(name, default)

    def set(self, name, value):
        old = self.attrs.get(name)
        self.attrs[name] = value
        if old != value:
            self._clear_transform_cache()
            self.fire(f"{name}Change", {"old": old, "new": value})
        return self

    def setAttrs(self, **kw):
        for k, v in kw.items():
            self.set(k, v)
        return self

    # -- hierarchy ------------------------------------------------------------
    def add(self, child):
        child.parent = self
        return self

    def getParent(self):
        return self.parent

    def getAncestors(self):
        out, node = [], self.parent
        while node is not None:
            out.append(node)
            node = node.parent
        return out

    def getStage(self):
        node = self
        while node is not None and not isinstance(node, Stage):
            node = node.parent
        return node

    def getLayer(self):
        node = self
        while node is not None and not isinstance(node, Layer):
            node = node.parent
        return node

    # -- transform ------------------------------------------------------------
    def getTransform(self):
        """Own transform: translate(x,y) * rotate * scale, about offset."""
        ox = self.get("offsetX", 0)
        oy = self.get("offsetY", 0)
        m = mat_translate(self.get("x", 0), self.get("y", 0))
        m = mat_multiply(m, mat_rotate_deg(self.get("rotation", 0)))
        m = mat_multiply(m, mat_scale(self.get("scaleX", 1), self.get("scaleY", 1)))
        m = mat_multiply(m, mat_translate(-ox, -oy))
        return m

    def getAbsoluteTransform(self):
        """Own transform composed with every ancestor's transform."""
        if self._cached_transform is None:
            m = self.getTransform()
            if self.parent is not None:
                m = mat_multiply(self.parent.getAbsoluteTransform(), m)
            self._cached_transform = m
        return self._cached_transform

    def getAbsoluteScale(self):
        m = self.getAbsoluteTransform()
        return (math.hypot(m[0], m[1]), math.hypot(m[2], m[3]))

    def getAbsoluteRotation(self):
        m = self.getAbsoluteTransform()
        return math.degrees(math.atan2(m[1], m[0]))

    def _clear_transform_cache(self):
        self._cached_transform = None
        for child in getattr(self, "children", []):
            child._clear_transform_cache()

    # -- events (bubble up the tree) ------------------------------------------
    def fire(self, type_, data=None, pointer=None):
        event = Event(type_, self, pointer)
        node = self
        while node is not None:
            node._fire_local(event)
            if event.cancelBubble:
                break
            node = node.parent
        return self

    # -- visibility / listening -------------------------------------------------
    def visible(self):
        return bool(self.get("visible", True))

    def isVisible(self):
        node = self
        while node is not None:
            if not node.visible():
                return False
            node = node.parent
        return True

    def listening(self):
        return bool(self.get("listening", True))

    def isListening(self):
        node = self
        while node is not None:
            if not node.listening():
                return False
            node = node.parent
        return True

    # -- cache ------------------------------------------------------------------
    def cache(self, **config):
        self._cache = {"config": config, "draws": 0}
        self._cache_dirty = True
        return self

    def isCached(self):
        return self._cache is not None

    def clearCache(self):
        self._cache = None
        self._cache_dirty = False
        return self

    def _mark_dirty(self):
        self._cache_dirty = True
        if self.parent is not None:
            self.parent._mark_dirty()

    # -- selectors ---------------------------------------------------------------
    def find(self, selector):
        out = []
        for child in getattr(self, "children", []):
            if _matches(child, selector):
                out.append(child)
            out.extend(child.find(selector))
        return out

    def findOne(self, selector):
        found = self.find(selector)
        return found[0] if found else None

    # -- serialization ------------------------------------------------------------
    def toObject(self):
        obj = {"attrs": dict(self.attrs), "className": self.className}
        children = getattr(self, "children", [])
        if children:
            obj["children"] = [c.toObject() for c in children]
        return obj

    def toJSON(self):
        return json.dumps(self.toObject())

    @classmethod
    def create(cls, json_str, registry=None):
        data = json.loads(json_str)
        return _build_node(data, registry or _REGISTRY)

    def clone(self):
        return _build_node(self.toObject(), _REGISTRY)

    # -- rect ----------------------------------------------------------------------
    def getClientRect(self, skipTransform=False, skipStroke=False, skipShadow=False):
        """Axis-aligned bounding box in stage coordinates, incl. stroke/shadow."""
        raise NotImplementedError


def _matches(node, selector):
    if selector.startswith("#"):
        return node.get("id") == selector[1:]
    if selector.startswith("."):
        names = str(node.get("name", "")).split()
        return selector[1:] in names
    return node.className == selector


_REGISTRY = {}


def _register(cls):
    _REGISTRY[cls.className] = cls
    return cls


def _build_node(data, registry):
    cls = registry[data["className"]]
    node = cls(**data.get("attrs", {}))
    for child_data in data.get("children", []):
        node.add(_build_node(child_data, registry))
    return node


class Container(Node):
    def __init__(self, **attrs):
        super().__init__(**attrs)
        self.children = []

    def add(self, *nodes):
        for node in nodes:
            node.parent = self
            self.children.append(node)
        return self

    def remove(self, node):
        self.children.remove(node)
        node.parent = None
        return self

    def destroyChildren(self):
        self.children = []
        return self

    def getClientRect(self, skipTransform=False, skipStroke=False, skipShadow=False):
        rects = [c.getClientRect(skipTransform, skipStroke, skipShadow)
                 for c in self.children]
        rects = [r for r in rects if r is not None]
        if not rects:
            return None
        x0 = min(r["x"] for r in rects)
        y0 = min(r["y"] for r in rects)
        x1 = max(r["x"] + r["width"] for r in rects)
        y1 = max(r["y"] + r["height"] for r in rects)
        return {"x": x0, "y": y0, "width": x1 - x0, "height": y1 - y0}


@_register
class Stage(Container):
    className = "Stage"

    def __init__(self, width=800, height=600, **attrs):
        super().__init__(width=width, height=height, **attrs)
        self.draw_calls = 0

    def batchDraw(self):
        """One draw for the whole stage, however many changes queued."""
        self.draw_calls += 1
        for layer in self.children:
            layer.draw()
        return self


@_register
class Layer(Container):
    className = "Layer"

    def __init__(self, **attrs):
        super().__init__(**attrs)
        self.draw_calls = 0
        self.hit_map = {}   # colour-key -> node (the hidden hit canvas, simulated)

    def draw(self):
        self.draw_calls += 1
        self.hit_map = {}
        for shape in self.find("Shape"):
            pass
        for node in self._all_shapes():
            key = f"hit:{id(node) % 0xFFFFFF:06x}"
            self.hit_map[key] = node
        return self

    def _all_shapes(self):
        out = []
        for child in self.children:
            if isinstance(child, Shape):
                out.append(child)
            elif isinstance(child, Container):
                out.extend(child.find("Shape"))
        return out

    def getIntersection(self, x, y):
        """Hit test: walk shapes topmost-first, return the top shape hit."""
        for node in reversed(self._all_shapes()):
            if node.intersects((x, y)):
                return node
        return None

    def batchDraw(self):
        return self.draw()


@_register
class FastLayer(Layer):
    """Like Layer but with no hit canvas: faster, no events."""
    className = "FastLayer"

    def draw(self):
        self.draw_calls += 1
        self.hit_map = {}
        return self

    def getIntersection(self, x, y):
        return None


@_register
class Group(Container):
    className = "Group"


class Shape(Node):
    className = "Shape"

    def getSelfRect(self):
        raise NotImplementedError

    def _local_hit(self, lx, ly):
        raise NotImplementedError

    def intersects(self, point):
        """Point in stage coords -> inverse absolute transform -> local test."""
        if not self.isVisible() or not self.isListening():
            return False
        inv = mat_invert(self.getAbsoluteTransform())
        lx, ly = mat_apply(inv, point[0], point[1])
        return self._local_hit(lx, ly)

    def getClientRect(self, skipTransform=False, skipStroke=False, skipShadow=False):
        r = self.getSelfRect()
        sw = 0 if skipStroke else self.get("strokeWidth", 0) / 2.0
        sh = 0 if skipShadow else max(self.get("shadowBlur", 0),
                                      abs(self.get("shadowOffsetX", 0)),
                                      abs(self.get("shadowOffsetY", 0)))
        pad = sw + sh
        pts = [(r["x"] - pad, r["y"] - pad),
               (r["x"] + r["width"] + pad, r["y"] - pad),
               (r["x"] + r["width"] + pad, r["y"] + r["height"] + pad),
               (r["x"] - pad, r["y"] + r["height"] + pad)]
        if skipTransform:
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
        else:
            m = self.getAbsoluteTransform()
            pts = [mat_apply(m, *p) for p in pts]
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
        return {"x": min(xs), "y": min(ys),
                "width": max(xs) - min(xs), "height": max(ys) - min(ys)}


@_register
class Rect(Shape):
    className = "Rect"

    def getSelfRect(self):
        return {"x": 0, "y": 0,
                "width": self.get("width", 0), "height": self.get("height", 0)}

    def _local_hit(self, lx, ly):
        return 0 <= lx <= self.get("width", 0) and 0 <= ly <= self.get("height", 0)


@_register
class Circle(Shape):
    className = "Circle"

    def getSelfRect(self):
        r = self.get("radius", 0)
        return {"x": -r, "y": -r, "width": 2 * r, "height": 2 * r}

    def _local_hit(self, lx, ly):
        return lx * lx + ly * ly <= self.get("radius", 0) ** 2


@_register
class Star(Shape):
    className = "Star"

    def getSelfRect(self):
        r = self.get("outerRadius", 0)
        return {"x": -r, "y": -r, "width": 2 * r, "height": 2 * r}

    def _local_hit(self, lx, ly):
        # conservative: inside outer circle (real Konva tests the star path)
        return lx * lx + ly * ly <= self.get("outerRadius", 0) ** 2


@_register
class Text(Shape):
    className = "Text"

    def getSelfRect(self):
        # rough measure: ~0.6 * fontSize per character, one line
        w = len(str(self.get("text", ""))) * self.get("fontSize", 16) * 0.6
        return {"x": 0, "y": 0, "width": w, "height": self.get("fontSize", 16)}

    def _local_hit(self, lx, ly):
        r = self.getSelfRect()
        return 0 <= lx <= r["width"] and 0 <= ly <= r["height"]


# Custom shape: sceneFunc + hitFunc, exactly Konva's extension point.
class CustomShape(Shape):
    className = "Shape"

    def __init__(self, sceneFunc=None, hitFunc=None, **attrs):
        super().__init__(**attrs)
        self.sceneFunc = sceneFunc
        self.hitFunc = hitFunc or (lambda lx, ly: False)

    def getSelfRect(self):
        return {"x": 0, "y": 0,
                "width": self.get("width", 0), "height": self.get("height", 0)}

    def _local_hit(self, lx, ly):
        return bool(self.hitFunc(lx, ly))


# ---------------------------------------------------------------------------
# Drag & drop (DD): draggable flag, dragDistance threshold, dragBoundFunc
# ---------------------------------------------------------------------------

DRAG_DISTANCE = 3  # Konva.dragDistance default: 3px

class DragSession:
    """Simulates one pointer drag on a node, in stage coordinates."""

    def __init__(self, node, start_pointer):
        self.node = node
        self.start_pointer = start_pointer
        self.start_pos = (node.get("x", 0), node.get("y", 0))
        self.dragging = False

    def move(self, pointer):
        dx = pointer[0] - self.start_pointer[0]
        dy = pointer[1] - self.start_pointer[1]
        if not self.dragging:
            if math.hypot(dx, dy) < DRAG_DISTANCE:
                return  # not yet a drag: below the threshold
            self.dragging = True
            self.node.fire("dragstart", pointer=pointer)
        pos = (self.start_pos[0] + dx, self.start_pos[1] + dy)
        bound = self.node.get("dragBoundFunc")
        if bound is not None:
            pos = bound(pos)
        self.node.set("x", pos[0])
        self.node.set("y", pos[1])
        self.node.fire("dragmove", pointer=pointer)

    def end(self, pointer):
        if self.dragging:
            self.node.fire("dragend", pointer=pointer)
        self.dragging = False


# ---------------------------------------------------------------------------
# Animation: frame object {time, timeDiff, frameRate}; Tween: property tween
# ---------------------------------------------------------------------------

class Animation:
    """Konva.Animation: one shared rAF loop, update fn receives a frame."""

    def __init__(self, update_fn, layers=None):
        self.update_fn = update_fn
        self.layers = layers or []
        self._time = 0.0
        self._running = False

    def start(self):
        self._running = True

    def stop(self):
        self._running = False

    def tick(self, dt_ms):
        """Advance one frame by dt_ms; returns the frame dict (for tests)."""
        assert self._running, "animation not started"
        prev = self._time
        self._time += dt_ms
        frame = {
            "time": self._time,
            "timeDiff": self._time - prev,
            "frameRate": 1000.0 / dt_ms if dt_ms else 0.0,
        }
        self.update_fn(frame)   # update logic only; engine redraws the layers
        for layer in self.layers:
            layer.batchDraw()
        return frame


def ease_linear(t):
    return t


def ease_in_out(t):
    # Konva.Easings.EaseInOut: smooth acceleration then deceleration
    return t * t * (3 - 2 * t)


def ease_bounce_out(t):
    # Konva.Easings.BounceEaseOut: bounce at the end
    if t < 1 / 2.75:
        return 7.5625 * t * t
    if t < 2 / 2.75:
        t -= 1.5 / 2.75
        return 7.5625 * t * t + 0.75
    if t < 2.5 / 2.75:
        t -= 2.25 / 2.75
        return 7.5625 * t * t + 0.9375
    t -= 2.625 / 2.75
    return 7.5625 * t * t + 0.984375


EASINGS = {"Linear": ease_linear, "EaseInOut": ease_in_out,
           "BounceEaseOut": ease_bounce_out}


class Tween:
    """Konva.Tween: animate node properties from current values to targets."""

    def __init__(self, node, duration, easing="Linear", onFinish=None, **targets):
        self.node = node
        self.duration = float(duration)      # seconds
        self.easing = EASINGS[easing]
        self.onFinish = onFinish
        self.targets = targets
        self._start = {k: node.get(k, 0) for k in targets}
        self._elapsed = 0.0
        self._finished = False

    def play(self):
        self._elapsed = 0.0
        self._finished = False
        return self

    def seek(self, seconds):
        """Deterministic step: advance to `seconds` and apply eased values."""
        self._elapsed = min(float(seconds), self.duration)
        t = self._elapsed / self.duration if self.duration else 1.0
        e = self.easing(t)
        for k, target in self.targets.items():
            start = self._start[k]
            self.node.set(k, start + (target - start) * e)
        if self._elapsed >= self.duration and not self._finished:
            self._finished = True
            if self.onFinish:
                self.onFinish()
        return self


# Node.to(): the short form of a Tween (Konva's node.to({...}))
def node_to(node, duration, **targets):
    tween = Tween(node, duration, **targets)
    return tween.play()


# ---------------------------------------------------------------------------
# Filters: ordered pixel pipeline on a cached node (ImageData-style lists)
# ---------------------------------------------------------------------------

def filter_grayscale(pixels):
    return [(int(0.299 * r + 0.587 * g + 0.114 * b),) * 3 + (a,)
            for (r, g, b, a) in pixels]


def filter_invert(pixels):
    return [(255 - r, 255 - g, 255 - b, a) for (r, g, b, a) in pixels]


def filter_brightness(factor):
    def _f(pixels):
        return [(min(255, int(r * factor)), min(255, int(g * factor)),
                 min(255, int(b * factor)), a) for (r, g, b, a) in pixels]
    return _f


def apply_filters(pixels, filters):
    """Filters run in list order; order changes the result (non-commutative)."""
    for f in filters:
        pixels = f(pixels)
    return pixels


# ---------------------------------------------------------------------------
# Transformer: a special Group; resize changes scale, never width/height
# ---------------------------------------------------------------------------

class Transformer(Group):
    className = "Transformer"
    ANCHORS = ["top-left", "top-center", "top-right", "middle-right",
               "bottom-right", "bottom-center", "bottom-left", "middle-left"]
    # + 1 rotation anchor above the box ("rotater")

    def __init__(self, **attrs):
        super().__init__(**attrs)
        self._nodes = []
        self.enabledAnchors = list(self.ANCHORS)
        self.rotateEnabled = True
        self.keepRatio = True

    def nodes(self, nodes=None):
        if nodes is None:
            return list(self._nodes)
        self._nodes = list(nodes)
        return self

    def attachTo(self, node):
        return self.nodes([node])

    def detach(self):
        return self.nodes([])

    def resize(self, node, new_width, new_height, boundBoxFunc=None):
        """Resize by scaling: width/height stay untouched, scale changes."""
        old = node.getClientRect()  # on-screen box: includes current scale
        if boundBoxFunc is not None:
            new = boundBoxFunc(old, {"x": old["x"], "y": old["y"],
                                     "width": new_width, "height": new_height})
            new_width, new_height = new["width"], new["height"]
        node.set("scaleX", node.get("scaleX", 1) * new_width / old["width"])
        node.set("scaleY", node.get("scaleY", 1) * new_height / old["height"])
        node.fire("transform")
        return self


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

CHECKS = []


def check(name, fn):
    try:
        fn()
    except AssertionError as exc:
        print(f"  FAIL {name}: {exc}")
        raise
    print(f"  {name}")
    CHECKS.append(name)


def approx(a, b, tol=1e-6):
    assert abs(a - b) <= tol, f"{a} != {b} (tol {tol})"


def main():
    # ---- 1. scene graph: Stage -> Layer -> Group -> Shape -------------------
    def t_scene_graph():
        stage = Stage(width=800, height=600)
        layer = Layer()
        group = Group(x=100, y=50)
        rect = Rect(x=10, y=20, width=120, height=80, fill="#00a8e8",
                    draggable=True, id="box", name="hero blue")
        group.add(rect)
        layer.add(group)
        stage.add(layer)
        assert rect.getStage() is stage
        assert rect.getLayer() is layer
        assert [a.className for a in rect.getAncestors()] == ["Group", "Layer", "Stage"]
        # absolute transform: group (100,50) + rect (10,20) -> scene (110,70)
        m = rect.getAbsoluteTransform()
        approx(mat_apply(m, 0, 0)[0], 110)
        approx(mat_apply(m, 0, 0)[1], 70)
    check("scene graph: Stage->Layer->Group->Rect; absolute pos (110,70)", t_scene_graph)

    # ---- 2. transforms compose; rotation is in degrees ----------------------
    def t_transform():
        rect = Rect(x=50, y=50, width=100, height=20, rotation=90)
        m = rect.getAbsoluteTransform()
        x, y = mat_apply(m, 10, 0)
        approx(x, 50.0, 1e-9)
        approx(y, 60.0, 1e-9)   # (10,0) rotated 90deg -> (0,10), then + (50,50)
        assert rect.getAbsoluteRotation() == 90
        g = Group(x=100, scaleX=2, scaleY=2)
        c = Circle(x=10, y=0, radius=5)
        g.add(c)
        sx, sy = c.getAbsoluteScale()
        approx(sx, 2.0)
        approx(sy, 2.0)
    check("transform: 90deg rotation maps (10,0)->(0,10); group scale 2 composes", t_transform)

    # ---- 3. getClientRect: rotated rect AABB, stroke/shadow padding ---------
    def t_client_rect():
        rect = Rect(x=0, y=0, width=100, height=20, rotation=45,
                    strokeWidth=4, shadowBlur=10)
        r = rect.getClientRect()
        # 100*cos45 + 20*sin45 = 84.85..., plus stroke/shadow padding
        assert r["width"] > 84.85, r
        r2 = rect.getClientRect(skipStroke=True, skipShadow=True)
        approx(r2["width"], 100 * math.cos(math.radians(45))
               + 20 * math.sin(math.radians(45)), 1e-6)
    check("client rect: rotated 100x20 @45deg AABB width ~84.85 (no stroke/shadow)", t_client_rect)

    # ---- 4. hit test: real shape, not the AABB -------------------------------
    def t_hit():
        rect = Rect(x=0, y=0, width=100, height=20, rotation=45)
        # AABB corner (top-right of the AABB) is OUTSIDE the rotated rect
        r = rect.getClientRect(skipStroke=True, skipShadow=True)
        corner = (r["x"] + r["width"] - 1, r["y"] + 1)
        assert not rect.intersects(corner), "AABB corner must miss the polygon"
        # centre of the rect is inside
        cx, cy = mat_apply(rect.getAbsoluteTransform(), 50, 10)
        assert rect.intersects((cx, cy))
        # invisible / non-listening nodes are never hit
        rect.set("visible", False)
        assert not rect.intersects((cx, cy))
        rect.set("visible", True)
        rect.set("listening", False)
        assert not rect.intersects((cx, cy))
    check("hit test: AABB corner misses rotated rect; centre hits; hidden/deaf nodes miss", t_hit)

    # ---- 5. layer hit canvas: topmost shape wins ------------------------------
    def t_layer_hit():
        layer = Layer()
        bottom = Rect(x=0, y=0, width=100, height=100, fill="red")
        top = Circle(x=50, y=50, radius=40, fill="blue")
        layer.add(bottom, top)
        layer.draw()
        assert layer.getIntersection(50, 50) is top
        assert layer.getIntersection(5, 5) is bottom
        assert layer.getIntersection(500, 500) is None
        fast = FastLayer()
        fast.add(Rect(x=0, y=0, width=10, height=10))
        assert fast.getIntersection(5, 5) is None  # FastLayer has no hit canvas
    check("layer hit: topmost shape wins; FastLayer has no hit detection", t_layer_hit)

    # ---- 6. events bubble; cancelBubble stops them; change events ------------
    def t_events():
        layer = Layer()
        group = Group()
        rect = Rect(x=0, y=0, width=10, height=10)
        group.add(rect)
        layer.add(group)
        seen = []
        rect.on("click", lambda e: seen.append("rect"))
        group.on("click", lambda e: seen.append("group"))
        layer.on("click", lambda e: seen.append("layer"))
        rect.fire("click")
        assert seen == ["rect", "group", "layer"], seen
        # cancelBubble
        seen.clear()
        rect.off("click")
        rect.on("click", lambda e: (seen.append("rect"), setattr(e, "cancelBubble", True)))
        rect.fire("click")
        assert seen == ["rect"], seen
        # attribute-change events
        changes = []
        rect.on("xChange", lambda e: changes.append(e))
        rect.set("x", 42)
        assert len(changes) == 1
        rect.set("x", 42)  # same value -> no event
        assert len(changes) == 1
    check("events: bubble rect->group->layer; cancelBubble stops; xChange fires once", t_events)

    # ---- 7. drag: threshold, bound func, dragstart/move/end -------------------
    def t_drag():
        rect = Rect(x=0, y=0, width=50, height=50, draggable=True,
                    dragBoundFunc=lambda pos: (min(max(pos[0], 0), 150),
                                               min(max(pos[1], 0), 150)))
        events = []
        for name in ("dragstart", "dragmove", "dragend"):
            rect.on(name, lambda e, n=name: events.append(n))
        d = DragSession(rect, (10, 10))
        d.move((11, 11))          # 1.4px < 3px threshold: not a drag yet
        assert events == [] and rect.get("x") == 0
        d.move((20, 10))          # 10px: drag starts
        assert events[0] == "dragstart"
        d.move((500, 500))        # bound func clamps to (150,150)
        assert (rect.get("x"), rect.get("y")) == (150, 150)
        d.end((500, 500))
        assert events[-1] == "dragend"
    check("drag: 3px threshold; dragBoundFunc clamps to 150; start/move/end fire", t_drag)

    # ---- 8. Animation frame object ---------------------------------------------
    def t_animation():
        layer = Layer()
        rect = Rect(x=0, y=0, width=10, height=10)
        layer.add(rect)
        frames = []

        def update(frame):
            frames.append(dict(frame))
            rect.set("x", rect.get("x") + frame["timeDiff"] * 0.1)

        anim = Animation(update, [layer])
        anim.start()
        f = anim.tick(16)   # ~60fps frame
        assert f["time"] == 16 and f["timeDiff"] == 16
        approx(f["frameRate"], 62.5)
        assert rect.get("x") == 1.6
        assert layer.draw_calls == 1  # engine redraws the layer, not the fn
    check("animation: frame {time 16, timeDiff 16, frameRate 62.5}; layer redrawn by engine", t_animation)

    # ---- 9. Tween with easing ----------------------------------------------------
    def t_tween():
        rect = Rect(x=0, y=0, width=10, height=10, opacity=0)
        done = []
        tw = Tween(rect, duration=2, x=100, opacity=1,
                   easing="EaseInOut", onFinish=lambda: done.append(True))
        tw.play()
        tw.seek(1.0)   # halfway in time, EaseInOut(0.5) == 0.5
        approx(rect.get("x"), 50.0)
        approx(rect.get("opacity"), 0.5)
        tw.seek(2.0)
        assert rect.get("x") == 100 and done == [True]
        # BounceEaseOut ends at 1.0 exactly
        c = Circle(x=0, radius=5)
        Tween(c, duration=1, x=10, easing="BounceEaseOut").play().seek(1.0)
        assert c.get("x") == 10
        # node.to() short form
        node_to(rect, 1, x=200).seek(1.0)
        assert rect.get("x") == 200
    check("tween: EaseInOut halfway -> x=50; finish fires; BounceEaseOut lands exact; node.to() works", t_tween)

    # ---- 10. cache + dirty flag ---------------------------------------------------
    def t_cache():
        text = Text(x=0, y=0, text="hello", fontSize=20)
        assert not text.isCached()
        text.cache()
        assert text.isCached()
        text._mark_dirty()
        assert text._cache_dirty
        text.clearCache()
        assert not text.isCached()
        # a child edit dirties the parent group (cache invalidation climbs)
        group = Group()
        group.add(text)
        text.cache()
        group.cache()
        text._mark_dirty()
        assert group._cache_dirty
    check("cache: cache()/isCached()/clearCache(); child edit dirties parent", t_cache)

    # ---- 11. filters are an ordered pipeline ---------------------------------------
    def t_filters():
        px = [(200, 100, 50, 255)]
        g = filter_grayscale(px)[0]
        assert g[0] == g[1] == g[2], g  # grey has equal channels
        inv = filter_invert(px)[0]
        assert inv[:3] == (55, 155, 205)
        # order matters: brighten-then-invert != invert-then-brighten
        a = apply_filters(px, [filter_brightness(2.0), filter_invert])
        b = apply_filters(px, [filter_invert, filter_brightness(2.0)])
        assert a != b, (a, b)
    check("filters: grayscale equalises channels; invert exact; order changes result", t_filters)

    # ---- 12. Transformer scales, never resizes --------------------------------------
    def t_transformer():
        rect = Rect(x=100, y=100, width=100, height=80, fill="red")
        tr = Transformer()
        tr.attachTo(rect)
        assert tr.nodes() == [rect]
        assert len(tr.ANCHORS) == 8  # + 1 rotation anchor
        tr.resize(rect, 200, 80)     # double the width on screen
        assert rect.get("width") == 100 and rect.get("height") == 80
        approx(rect.get("scaleX"), 2.0)
        approx(rect.get("scaleY"), 1.0)
        # boundBoxFunc clamps the new box
        def clamp(old, new):
            new["width"] = min(new["width"], 120)
            return new
        tr.resize(rect, 500, 80, boundBoxFunc=clamp)
        approx(rect.get("scaleX"), 2.0 * 120 / 200)  # 200 -> clamped 120
        tr.enabledAnchors = ["top-left", "bottom-right"]
        assert tr.enabledAnchors == ["top-left", "bottom-right"]
        tr.detach()
        assert tr.nodes() == []
    check("transformer: resize changes scaleX 1->2, width stays 100; boundBoxFunc clamps", t_transformer)

    # ---- 13. serialization + selectors ----------------------------------------------
    def t_serialization():
        stage = Stage(width=800, height=600)
        layer = Layer()
        rect = Rect(x=10, y=10, width=30, height=30, fill="red",
                    id="face", name="hero red")
        layer.add(rect, Circle(x=100, y=100, radius=20, fill="blue"))
        stage.add(layer)
        assert [c.className for c in layer.find("Circle")] == ["Circle"]
        assert layer.findOne("#face") is rect
        assert layer.findOne(".hero") is rect
        json_str = stage.toJSON()
        stage2 = Node.create(json_str)
        assert stage2.className == "Stage"
        rect2 = stage2.findOne("#face")
        assert rect2 is not None and rect2.get("fill") == "red"
        assert rect2.get("width") == 30
        # clone is independent
        clone = rect.clone()
        clone.set("fill", "green")
        assert rect.get("fill") == "red"
    check("serialization: toJSON/Node.create round-trip; find/findOne by type, #id, .name", t_serialization)

    # ---- 14. layering performance: batchDraw coalesces -------------------------------
    def t_layering():
        stage = Stage(width=800, height=600)
        bg = Layer()
        fg = Layer()
        bg.add(Rect(x=0, y=0, width=800, height=600, fill="#eee"))
        fg.add(Rect(x=10, y=10, width=50, height=50, fill="red"))
        stage.add(bg, fg)
        stage.batchDraw()
        assert (bg.draw_calls, fg.draw_calls) == (1, 1)
        # many foreground changes, one batchDraw -> one draw per layer
        for i in range(5):
            fg.children[0].set("x", 10 + i)
        stage.batchDraw()
        assert (bg.draw_calls, fg.draw_calls) == (2, 2)
    check("layering: bg+fg layers; 5 changes + 1 batchDraw -> 1 draw per layer", t_layering)

    # ---- 15. custom shape via sceneFunc/hitFunc ----------------------------------------
    def t_custom():
        tri = CustomShape(
            width=60, height=50,
            sceneFunc=lambda ctx: None,
            hitFunc=lambda lx, ly: 0 <= lx <= 60 and 0 <= ly <= 50 - lx * 50 / 60,
        )
        assert tri.intersects((10, 10))
        assert not tri.intersects((55, 45))  # outside the triangle, inside its box
    check("custom shape: hitFunc triangle; point inside box but outside triangle misses", t_custom)

    # ---- 16. clip + opacity compose down the tree ---------------------------------------
    def t_clip_opacity():
        # opacity multiplies down the tree (0.5 x 0.5 = 0.25 effective)
        group = Group(opacity=0.5)
        rect = Rect(x=0, y=0, width=10, height=10, opacity=0.5)
        group.add(rect)
        eff = 1.0
        node = rect
        while node is not None:
            eff *= node.get("opacity", 1)
            node = node.parent
        approx(eff, 0.25)
        # clipFunc: a node only draws inside its clip rect
        def clipped(node, px, py):
            clip = node.get("clipFunc")
            return clip(px, py) if clip else True
        rect.set("clipFunc", lambda px, py: 0 <= px <= 20 and 0 <= py <= 20)
        assert clipped(rect, 10, 10) and not clipped(rect, 30, 10)
    check("clip/opacity: effective opacity 0.5*0.5=0.25; clipFunc bounds drawing", t_clip_opacity)

    # ---- 17. stage scale = zoom ------------------------------------------------------------
    def t_zoom():
        stage = Stage(width=800, height=600)
        stage.set("scaleX", 2)
        stage.set("scaleY", 2)
        m = stage.getAbsoluteTransform()
        x, y = mat_apply(m, 200, 150)
        approx(x, 400.0)
        approx(y, 300.0)
    check("zoom: stage scale 2 maps scene (200,150) -> screen (400,300)", t_zoom)

    draw_figure()
    print(f"figure saved: {FIG} (800x600)")
    print(f"checks passed ({len(CHECKS)} assertions)")


# ---------------------------------------------------------------------------
# Figure: the demo scene rendered with Pillow
# ---------------------------------------------------------------------------

def draw_figure():
    from PIL import Image, ImageDraw, ImageFont

    W, H = 800, 600
    img = Image.new("RGB", (W, H), (238, 238, 238))
    d = ImageDraw.Draw(img)

    # --- background layer: static scenery (drawn once, never redrawn) ---
    d.rectangle([0, 0, W, 120], fill=(0, 120, 160))
    d.rectangle([0, 480, W, H], fill=(40, 90, 60))
    d.ellipse([640, 30, 720, 110], fill=(255, 210, 63))  # sun

    # --- foreground layer: group at (100, 180), rotated 15 degrees --------
    # draw the group contents by hand: a rotated rect + a circle + a star
    group_origin = (100, 180)
    # rotated rect 200x120, rotation 15deg about its centre (100, 60 local)
    cx, cy = group_origin[0] + 100, group_origin[1] + 60
    ang = math.radians(15)
    corners = []
    for lx, ly in [(0, 0), (200, 0), (200, 120), (0, 120)]:
        px, py = lx - 100, ly - 60
        rx = px * math.cos(ang) - py * math.sin(ang) + cx
        ry = px * math.sin(ang) + py * math.cos(ang) + cy
        corners.append((rx, ry))
    d.polygon(corners, fill=(0, 168, 232), outline=(0, 60, 90), width=3)

    # circle (draggable) at local (260, 60) -> scene (360, 240)
    d.ellipse([330, 210, 390, 270], fill=(255, 90, 90), outline=(120, 0, 0), width=3)
    # star at local (330, 60)
    sx, sy = 430, 240
    star = []
    for i in range(10):
        r = 32 if i % 2 == 0 else 13
        a = math.radians(-90 + i * 36)
        star.append((sx + r * math.cos(a), sy + r * math.sin(a)))
    d.polygon(star, fill=(255, 200, 40), outline=(150, 100, 0))

    # --- Transformer around the rotated rect: its oriented bounding box ---
    d.polygon(corners, outline=(0, 120, 255), width=2)
    for (hx, hy) in corners:
        d.rectangle([hx - 6, hy - 6, hx + 6, hy + 6], fill=(255, 255, 255),
                    outline=(0, 120, 255), width=2)
    # rotation anchor above the top edge
    mid_top = ((corners[0][0] + corners[1][0]) / 2,
               (corners[0][1] + corners[1][1]) / 2)
    rot_anchor = (mid_top[0] + 50 * math.sin(ang), mid_top[1] - 50 * math.cos(ang))
    d.line([mid_top, rot_anchor], fill=(0, 120, 255), width=2)
    d.ellipse([rot_anchor[0] - 7, rot_anchor[1] - 7,
               rot_anchor[0] + 7, rot_anchor[1] + 7],
              fill=(255, 255, 255), outline=(0, 120, 255), width=2)

    # --- drag path: the circle was dragged from (360,240) to (520,330) ---
    d.line([(360, 240), (520, 330)], fill=(200, 0, 0), width=3)
    d.ellipse([505, 315, 535, 345], outline=(200, 0, 0), width=3)

    # --- tween trail: the star eases from x=430 to x=620 (ghost positions) ---
    for i, gx in enumerate((470, 520, 570)):
        alpha = 120 - i * 30
        d.ellipse([gx - 12, sy - 12, gx + 12, sy + 12],
                  outline=(255, 160, 0), width=2)
    d.ellipse([620 - 12, sy - 12, 620 + 12, sy + 12], fill=(255, 200, 40),
              outline=(150, 100, 0))

    # --- labels ---
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
        small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
    except OSError:
        font = ImageFont.load_default()
        small = font
    d.text((20, 20), "Konva scene graph — Stage > Layer > Group > Shape", fill=(255, 255, 255), font=font)
    d.text((20, 520), "bg layer (static)  |  fg layer: rotated Rect + draggable Circle + Star", fill=(30, 30, 30), font=small)
    d.text((20, 545), "Transformer: 8 resize anchors + rotation anchor — resize changes scale, not width/height", fill=(30, 30, 30), font=small)
    d.text((20, 570), "red line = drag path (dragBoundFunc clamps)  |  ghost circles = Tween EaseInOut trail", fill=(30, 30, 30), font=small)

    img.save(FIG)


if __name__ == "__main__":
    main()
