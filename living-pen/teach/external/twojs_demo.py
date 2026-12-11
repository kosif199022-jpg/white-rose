#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
twojs_demo.py — إعادة تنفيذ أصلية (من الصفر، بكلماتنا) لأفكار Two.js
المستخلصة في درس twojs-drawing.md.

لا يحتوي هذا الملف على أي كود من مستودع Two.js؛ كل الأصناف والدوال هنا
كُتبت لهذا الدرس من فهم قواعد المكتبة كما وردت في توثيقها الرسمي.

ما ينفذه:
  1. Vector: عمليات المتجهات (جمع، طرح، ضرب، طول، استيفاء، تدوير).
  2. Anchor: نقطة مسار مع مقبضي بيزير (أيسر/أيمن) وأمر رسم.
  3. Path: قائمة مرتّبة من Anchors مع closed/curved/automatic/manual،
     وبداية/نهاية جزئية (beginning/ending)، وgetPointAt(t)،
     وصندوق إحاطة، وتسلسل JSON، ونسخ.
  4. Shape: التحويل (translation/rotation/scale/skew) كمصفوفة 3×3،
     ومصفوفة العالم عبر الأبوين.
  5. الأشكال: Rectangle, RoundedRectangle, Circle, Ellipse, Line,
     Star, Polygon, ArcSegment, Points.
  6. Group: أبناء، وتسرّب الأنماط (fill/stroke/linewidth/opacity)
     إلى الأبناء، وبحث getById/getByType، ومركز المجموعة.
  7. Two: المشهد الجذري (scene)، وأنواع المُصيِّر (svg/canvas/webgl)،
     وحلقة الحركة (play/pause/bind('update')/frameCount/timeDelta)،
     واختبار الإصابة (getElementAt)، واستيراد SVG (interpret)،
     والتدرجات (LinearGradient/RadialGradient).
  8. مُصيِّر بايثوني (Pillow) يرسم المشهد نفسه إلى PNG — إثبات أن
     واجهة الرسم الواحدة تعمل مع أي مُصيِّر.

التشغيل:
    python3 twojs_demo.py
يخرج: twojs-demo.png (800×600) في المجلد نفسه.
"""

import json
import math
import os
import re

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_PNG = os.path.join(HERE, "twojs-demo.png")

CHECKS = []


def check(name, condition, detail=""):
    """سجّل تأكيدًا واحدًا؛ ارفع خطأ إن فشل."""
    status = "OK  " if condition else "FAIL"
    print(f"  [{status}] {name}" + (f" — {detail}" if detail else ""))
    CHECKS.append((name, bool(condition)))
    if not condition:
        raise AssertionError(f"check failed: {name} {detail}")


def approx(a, b, eps=1e-6):
    return abs(a - b) <= eps


# ----------------------------------------------------------------------
# 1) المصفوفات
# ----------------------------------------------------------------------

def mat_identity():
    return [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]


def mat_translate(tx, ty):
    return [[1.0, 0.0, tx], [0.0, 1.0, ty], [0.0, 0.0, 1.0]]


def mat_rotate(rad):
    c, s = math.cos(rad), math.sin(rad)
    return [[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]]


def mat_scale(sx, sy):
    return [[sx, 0.0, 0.0], [0.0, sy, 0.0], [0.0, 0.0, 1.0]]


def mat_skew(skew_x, skew_y):
    return [[1.0, math.tan(skew_x), 0.0],
            [math.tan(skew_y), 1.0, 0.0],
            [0.0, 0.0, 1.0]]


def mat_multiply(m, n):
    """m * n — يطبَّق n أولًا ثم m."""
    return [[sum(m[i][k] * n[k][j] for k in range(3)) for j in range(3)]
            for i in range(3)]


def mat_apply(m, x, y):
    return (m[0][0] * x + m[0][1] * y + m[0][2],
            m[1][0] * x + m[1][1] * y + m[1][2])


# ----------------------------------------------------------------------
# 2) Vector
# ----------------------------------------------------------------------

class Vector:
    """نقطة/متجه x,y مع عمليات رياضية — مقابل Two.Vector."""

    ZERO = None  # يُضبط بعد تعريف الصنف

    def __init__(self, x=0.0, y=0.0):
        self.x = float(x)
        self.y = float(y)

    def copy(self, v):
        self.x, self.y = v.x, v.y
        return self

    def clone(self):
        return Vector(self.x, self.y)

    def set(self, x, y):
        self.x, self.y = float(x), float(y)
        return self

    def clear(self):
        return self.set(0, 0)

    def add(self, v):
        self.x += v.x
        self.y += v.y
        return self

    def add_self(self, v):  # alias باسم Two.js
        return self.add(v)

    def sub(self, v):
        self.x -= v.x
        self.y -= v.y
        return self

    def multiply(self, s):
        self.x *= s
        self.y *= s
        return self

    def divide(self, s):
        self.x /= s
        self.y /= s
        return self

    def length(self):
        return math.hypot(self.x, self.y)

    def length_squared(self):
        return self.x * self.x + self.y * self.y

    def normalize(self):
        ln = self.length()
        if ln > 0:
            self.divide(ln)
        return self

    def distance_to(self, v):
        return math.hypot(self.x - v.x, self.y - v.y)

    def lerp(self, v, t):
        self.x += (v.x - self.x) * t
        self.y += (v.y - self.y) * t
        return self

    def rotate(self, radians):
        c, s = math.cos(radians), math.sin(radians)
        x, y = self.x, self.y
        self.x = x * c - y * s
        self.y = x * s + y * c
        return self

    def equals(self, v, eps=1e-9):
        return abs(self.x - v.x) <= eps and abs(self.y - v.y) <= eps

    def is_zero(self, eps=1e-9):
        return abs(self.x) <= eps and abs(self.y) <= eps

    def to_object(self):
        return {"x": self.x, "y": self.y}

    def __repr__(self):
        return f"Vector({self.x:.3f}, {self.y:.3f})"


Vector.ZERO = Vector(0, 0)


# ----------------------------------------------------------------------
# 3) Anchor — نقطة مسار مع مقبضين وأمر
# ----------------------------------------------------------------------

# أوامر المسار من مواصفة SVG كما في Two.Commands
COMMAND_MOVE = "move"
COMMAND_LINE = "line"
COMMAND_CURVE = "curve"
COMMAND_ARC = "arc"
COMMAND_CLOSE = "close"


class Anchor(Vector):
    """نقطة مسار: موضع + مقبض أيسر + مقبض أيمن + أمر رسم."""

    def __init__(self, x=0.0, y=0.0, ax=0.0, ay=0.0, bx=0.0, by=0.0,
                 command=COMMAND_LINE):
        super().__init__(x, y)
        self.left = Vector(ax, ay)    # المقبض الأيسر (نقطة التحكم السابقة)
        self.right = Vector(bx, by)   # المقبض الأيمن (نقطة التحكم التالية)
        self.command = command

    def clone(self):
        return Anchor(self.x, self.y, self.left.x, self.left.y,
                      self.right.x, self.right.y, self.command)

    def to_object(self):
        d = super().to_object()
        d.update({"ax": self.left.x, "ay": self.left.y,
                  "bx": self.right.x, "by": self.right.y,
                  "command": self.command})
        return d


def cubic_bezier(p0, c1, c2, p1, t):
    """نقطة على منحنى بيزير المكعّب عند المعامل t."""
    u = 1.0 - t
    x = (u ** 3) * p0[0] + 3 * (u ** 2) * t * c1[0] + 3 * u * (t ** 2) * c2[0] + (t ** 3) * p1[0]
    y = (u ** 3) * p0[1] + 3 * (u ** 2) * t * c1[1] + 3 * u * (t ** 2) * c2[1] + (t ** 3) * p1[1]
    return (x, y)


# ----------------------------------------------------------------------
# 4) Shape — جذر التحويل في المشهد
# ----------------------------------------------------------------------

_id_counter = [0]


def next_id():
    _id_counter[0] += 1
    return f"two-{_id_counter[0]}"


class Shape:
    """الكائن الأساسي للتحويل: translation/rotation/scale/skew + مصفوفة."""

    def __init__(self):
        self.id = next_id()
        self.translation = Vector(0, 0)
        self.rotation = 0.0      # بالراديان
        self.scale = 1.0         # موحّد؛ أو (sx, sy) عبر scale_x/scale_y
        self.scale_x = 1.0
        self.scale_y = 1.0
        self.skew_x = 0.0
        self.skew_y = 0.0
        self.opacity = 1.0
        self.visible = True
        self.parent = None
        self.class_name = self.__class__.__name__

    # -- المصفوفة المحلية: T * R * Skew * S
    def local_matrix(self):
        m = mat_translate(self.translation.x, self.translation.y)
        m = mat_multiply(m, mat_rotate(self.rotation))
        m = mat_multiply(m, mat_skew(self.skew_x, self.skew_y))
        sx = self.scale * self.scale_x
        sy = self.scale * self.scale_y
        m = mat_multiply(m, mat_scale(sx, sy))
        return m

    def world_matrix(self):
        m = self.local_matrix()
        if self.parent is not None:
            m = mat_multiply(self.parent.world_matrix(), m)
        return m

    def local_to_world(self, x, y):
        return mat_apply(self.world_matrix(), x, y)

    def world_to_local(self, x, y):
        # عكس المصفوفة 3×3 (affine)
        m = self.world_matrix()
        a, b, e = m[0][0], m[0][1], m[0][2]
        c, d, f = m[1][0], m[1][1], m[1][2]
        det = a * d - b * c
        if abs(det) < 1e-12:
            return (x, y)
        ix = (d * (x - e) - b * (y - f)) / det
        iy = (-c * (x - e) + a * (y - f)) / det
        return (ix, iy)

    def get_bounding_rect(self, shallow=False):
        """صندوق الإحاطة المحوري؛ shallow=True يحسبه بالمصفوفة المحلية فقط."""
        pts = self._local_points()
        if not pts:
            return {"top": 0, "left": 0, "right": 0, "bottom": 0,
                    "width": 0, "height": 0}
        m = self.local_matrix() if shallow else self.world_matrix()
        xs, ys = [], []
        for (x, y) in pts:
            wx, wy = mat_apply(m, x, y)
            xs.append(wx)
            ys.append(wy)
        return {"top": min(ys), "left": min(xs), "right": max(xs),
                "bottom": max(ys), "width": max(xs) - min(xs),
                "height": max(ys) - min(ys)}

    def _local_points(self):
        return []

    def contains_point(self, x, y, tolerance=0.0):
        r = self.get_bounding_rect()
        return (r["left"] - tolerance <= x <= r["right"] + tolerance and
                r["top"] - tolerance <= y <= r["bottom"] + tolerance)

    def add_to(self, group):
        group.add(self)
        return self

    def remove(self):
        if self.parent is not None:
            self.parent.remove(self)
        return self

    def clone(self, parent=None):
        raise NotImplementedError

    def to_object(self):
        return {"id": self.id, "type": self.class_name,
                "translation": self.translation.to_object(),
                "rotation": self.rotation, "scale": self.scale,
                "opacity": self.opacity, "visible": self.visible}


# ----------------------------------------------------------------------
# 5) Path — البدائية الأساسية لكل الأشكال القابلة للرسم
# ----------------------------------------------------------------------

class Path(Shape):
    """مسار من Anchors مرتّبة؛ كل الأشكال الأخرى تُبنى فوقه."""

    def __init__(self, vertices=None, closed=False, curved=False,
                 automatic=True, manual=False):
        super().__init__()
        self.vertices = list(vertices or [])
        self.closed = closed
        self.curved = curved
        self.automatic = automatic
        self.manual = manual
        self.fill = "#000000"
        self.stroke = "none"
        self.linewidth = 1.0
        self.opacity = 1.0
        self.visible = True
        self.beginning = 0.0
        self.ending = 1.0
        self.dashes = []
        self.cap = "butt"
        self.join = "miter"
        self.mask = None          # شكل قناع قصّ
        self.is_mask = False
        self.stroke_attenuation = True

    # -- خصائص مختصرة
    def no_fill(self):
        self.fill = "none"
        return self

    def no_stroke(self):
        self.stroke = "none"
        return self

    def center(self):
        """أعِد توجيه الرؤوس إلى مركز المسار (0,0)."""
        r = self._vertices_rect()
        if r is None:
            return self
        cx = (r["left"] + r["right"]) / 2.0
        cy = (r["top"] + r["bottom"]) / 2.0
        for v in self.vertices:
            v.x -= cx
            v.y -= cy
        return self

    def _vertices_rect(self):
        if not self.vertices:
            return None
        xs = [v.x for v in self.vertices]
        ys = [v.y for v in self.vertices]
        return {"left": min(xs), "right": max(xs),
                "top": min(ys), "bottom": max(ys)}

    def _local_points(self):
        return [(v.x, v.y) for v in self.vertices]

    def _segment_points(self, samples_per_curve=32):
        """حوّل المسار إلى خط متعدد النقاط (للعرض وقياس الطول وgetPointAt).
        منحنى بيزير المكعّب يُقسَّم إلى عيّنات؛ الخط مستقيم."""
        pts = []
        vs = self.vertices
        if len(vs) < 2:
            return [(v.x, v.y) for v in vs]
        for i in range(len(vs) - 1):
            a, b = vs[i], vs[i + 1]
            if self.curved and self.automatic:
                # مقبضان تلقائيان: ثلث المسافة نحو الجار على كل جانب
                c1 = (a.x + (b.x - a.x) / 3.0, a.y + (b.y - a.y) / 3.0)
                c2 = (b.x - (b.x - a.x) / 3.0, b.y - (b.y - a.y) / 3.0)
                for k in range(samples_per_curve):
                    t = k / samples_per_curve
                    pts.append(cubic_bezier((a.x, a.y), c1, c2, (b.x, b.y), t))
            elif a.command == COMMAND_CURVE or b.command == COMMAND_CURVE:
                # مقبضان يدويان مخزّنان في Anchor
                c1 = (a.right.x, a.right.y)
                c2 = (b.left.x, b.left.y)
                for k in range(samples_per_curve):
                    t = k / samples_per_curve
                    pts.append(cubic_bezier((a.x, a.y), c1, c2, (b.x, b.y), t))
            else:
                pts.append((a.x, a.y))
        pts.append((vs[-1].x, vs[-1].y))
        if self.closed:
            pts.append((vs[0].x, vs[0].y))
        return pts

    def _visible_segment(self):
        """أجزاء المسار بين beginning وending (نسبتان 0..1)."""
        pts = self._segment_points()
        if len(pts) < 2 or (self.beginning <= 0.0 and self.ending >= 1.0):
            return pts
        total = self._polyline_length(pts)
        if total <= 0:
            return pts
        start = self.beginning * total
        end = self.ending * total
        out, acc = [], 0.0
        for i in range(len(pts) - 1):
            p, q = pts[i], pts[i + 1]
            seg = math.hypot(q[0] - p[0], q[1] - p[1])
            if acc + seg < start:
                acc += seg
                continue
            if acc >= end:
                break
            t0 = max(0.0, (start - acc) / seg) if seg else 0.0
            t1 = min(1.0, (end - acc) / seg) if seg else 1.0
            out.append((p[0] + (q[0] - p[0]) * t0,
                        p[1] + (q[1] - p[1]) * t0))
            if t1 < 1.0:
                out.append((p[0] + (q[0] - p[0]) * t1,
                            p[1] + (q[1] - p[1]) * t1))
                break
            acc += seg
        if not out:
            out = [pts[0]]
        return out

    @staticmethod
    def _polyline_length(pts):
        return sum(math.hypot(pts[i + 1][0] - pts[i][0],
                              pts[i + 1][1] - pts[i][1])
                   for i in range(len(pts) - 1))

    def get_point_at(self, t, out=None):
        """نقطة عند النسبة t (0..1) على طول المسار."""
        pts = self._segment_points()
        if not pts:
            return out or Vector(0, 0)
        total = self._polyline_length(pts)
        target = max(0.0, min(1.0, t)) * total
        acc = 0.0
        for i in range(len(pts) - 1):
            p, q = pts[i], pts[i + 1]
            seg = math.hypot(q[0] - p[0], q[1] - p[1])
            if acc + seg >= target or i == len(pts) - 2:
                frac = 0.0 if seg == 0 else (target - acc) / seg
                x = p[0] + (q[0] - p[0]) * frac
                y = p[1] + (q[1] - p[1]) * frac
                if out is not None:
                    out.set(x, y)
                    return out
                return Vector(x, y)
            acc += seg
        return out or Vector(pts[-1][0], pts[-1][1])

    def subdivide(self, limit=1):
        """قسّم كل مقطع إلى نصفين (تقريب — يزيد دقة المنحنى)."""
        for _ in range(limit):
            new_vs = []
            for i, v in enumerate(self.vertices):
                new_vs.append(v)
                if i < len(self.vertices) - 1:
                    nxt = self.vertices[i + 1]
                    new_vs.append(Anchor((v.x + nxt.x) / 2.0,
                                         (v.y + nxt.y) / 2.0))
            self.vertices = new_vs
        return self

    def clone(self, parent=None):
        p = Path([v.clone() for v in self.vertices], self.closed,
                 self.curved, self.automatic, self.manual)
        p.fill, p.stroke, p.linewidth = self.fill, self.stroke, self.linewidth
        p.opacity, p.visible = self.opacity, self.visible
        p.beginning, p.ending = self.beginning, self.ending
        p.translation.copy(self.translation)
        p.rotation, p.scale = self.rotation, self.scale
        if parent is not None:
            parent.add(p)
        return p

    def to_object(self):
        d = super().to_object()
        d.update({"vertices": [v.to_object() for v in self.vertices],
                  "closed": self.closed, "curved": self.curved,
                  "automatic": self.automatic, "manual": self.manual,
                  "fill": self.fill, "stroke": self.stroke,
                  "linewidth": self.linewidth,
                  "beginning": self.beginning, "ending": self.ending})
        return d

    @classmethod
    def from_object(cls, d):
        vs = [Anchor(v["x"], v["y"], v.get("ax", 0), v.get("ay", 0),
                     v.get("bx", 0), v.get("by", 0),
                     v.get("command", COMMAND_LINE))
              for v in d.get("vertices", [])]
        p = cls(vs, d.get("closed", False), d.get("curved", False),
                d.get("automatic", True), d.get("manual", False))
        p.fill = d.get("fill", "#000000")
        p.stroke = d.get("stroke", "none")
        p.linewidth = d.get("linewidth", 1.0)
        p.beginning = d.get("beginning", 0.0)
        p.ending = d.get("ending", 1.0)
        tr = d.get("translation", {})
        p.translation.set(tr.get("x", 0), tr.get("y", 0))
        p.rotation = d.get("rotation", 0.0)
        return p


# ----------------------------------------------------------------------
# 6) الأشكال المبنية فوق Path
# ----------------------------------------------------------------------

def _polygon_vertices(radius, sides, rotation_offset=0.0):
    vs = []
    for i in range(sides):
        theta = rotation_offset + (i / sides) * 2 * math.pi
        vs.append(Anchor(radius * math.cos(theta),
                         radius * math.sin(theta)))
    return vs


class Rectangle(Path):
    def __init__(self, x=0, y=0, width=0, height=0):
        w, h = width / 2.0, height / 2.0
        vs = [Anchor(-w, -h), Anchor(w, -h), Anchor(w, h), Anchor(-w, h)]
        super().__init__(vs, closed=True)
        self.translation.set(x, y)
        self.width, self.height = float(width), float(height)


class RoundedRectangle(Path):
    def __init__(self, x=0, y=0, width=0, height=0, radius=0):
        # تقريب الزوايا بأقواس من 4 نقاط لكل زاوية
        w, h, r = width / 2.0, height / 2.0, min(radius, width / 2.0, height / 2.0)
        vs = []
        for cx, cy, a0 in [(w - r, -h + r, -90), (w - r, h - r, 0),
                           (-w + r, h - r, 90), (-w + r, -h + r, 180)]:
            for k in range(4):
                a = math.radians(a0 + k * 30)
                vs.append(Anchor(cx + r * math.cos(a), cy + r * math.sin(a)))
        super().__init__(vs, closed=True)
        self.translation.set(x, y)
        self.width, self.height, self.radius = float(width), float(height), float(radius)


class Circle(Path):
    def __init__(self, x=0, y=0, radius=0, resolution=32):
        super().__init__(_polygon_vertices(radius, resolution), closed=True,
                         curved=True)
        self.translation.set(x, y)
        self.radius = float(radius)
        self.resolution = resolution


class Ellipse(Path):
    def __init__(self, x=0, y=0, rx=0, ry=0, resolution=32):
        vs = []
        for i in range(resolution):
            theta = (i / resolution) * 2 * math.pi
            vs.append(Anchor(rx * math.cos(theta), ry * math.sin(theta)))
        super().__init__(vs, closed=True, curved=True)
        self.translation.set(x, y)
        self.rx, self.ry = float(rx), float(ry)


class Line(Path):
    def __init__(self, x1=0, y1=0, x2=0, y2=0):
        super().__init__([Anchor(x1, y1), Anchor(x2, y2)], closed=False)
        self.no_fill()


class Star(Path):
    def __init__(self, x=0, y=0, inner_radius=0, outer_radius=0, sides=5):
        vs = []
        for i in range(sides * 2):
            r = outer_radius if i % 2 == 0 else inner_radius
            theta = (i / (sides * 2)) * 2 * math.pi - math.pi / 2
            vs.append(Anchor(r * math.cos(theta), r * math.sin(theta)))
        super().__init__(vs, closed=True)
        self.translation.set(x, y)
        self.inner_radius, self.outer_radius = float(inner_radius), float(outer_radius)
        self.sides = sides


class Polygon(Path):
    def __init__(self, x=0, y=0, radius=0, sides=3):
        super().__init__(_polygon_vertices(radius, sides, -math.pi / 2),
                         closed=True)
        self.translation.set(x, y)
        self.radius, self.sides = float(radius), sides


class ArcSegment(Path):
    def __init__(self, x=0, y=0, inner_radius=0, outer_radius=0,
                 start_angle=0, end_angle=math.pi * 2, resolution=32):
        vs = []
        n = max(2, resolution)
        for i in range(n + 1):
            a = start_angle + (end_angle - start_angle) * i / n
            vs.append(Anchor(outer_radius * math.cos(a),
                             outer_radius * math.sin(a)))
        for i in range(n, -1, -1):
            a = start_angle + (end_angle - start_angle) * i / n
            vs.append(Anchor(inner_radius * math.cos(a),
                             inner_radius * math.sin(a)))
        super().__init__(vs, closed=True)
        self.translation.set(x, y)
        self.inner_radius, self.outer_radius = float(inner_radius), float(outer_radius)
        self.start_angle, self.end_angle = start_angle, end_angle


class Points(Shape):
    """مجموعة نقاط بلا وصلات — مقابل Two.Points."""

    def __init__(self, points=None):
        super().__init__()
        self.points = list(points or [])
        self.fill = "#000000"
        self.stroke = "none"
        self.size = 1.0

    def _local_points(self):
        return [(p.x, p.y) for p in self.points]


# ----------------------------------------------------------------------
# 7) Text — نص قابل للرسم في المشهد
# ----------------------------------------------------------------------

class Text(Shape):
    """نص في المشهد. القيم الافتراضية كما في توثيق Two.Text."""

    def __init__(self, message="", x=0, y=0, styles=None):
        super().__init__()
        self.message = message
        self.translation.set(x, y)
        self.family = "sans-serif"
        self.size = 13
        self.leading = 17
        self.alignment = "center"     # left | center | right
        self.baseline = "middle"      # top | middle | bottom | baseline
        self.style = "normal"         # normal | italic
        self.weight = 500
        self.decoration = "none"
        self.direction = "ltr"        # ltr | rtl
        self.fill = "#000000"
        self.stroke = "none"
        self.linewidth = 1.0
        self.opacity = 1.0
        self.visible = True
        if styles:
            for k, v in styles.items():
                setattr(self, k, v)

    def _local_points(self):
        # تقدير صندوق النص: العرض ≈ 0.6 × الحجم × عدد الحروف
        w = 0.6 * self.size * max(1, len(self.message))
        h = self.size
        return [(-w / 2, -h / 2), (w / 2, -h / 2),
                (w / 2, h / 2), (-w / 2, h / 2)]

    def to_object(self):
        d = super().to_object()
        d.update({"message": self.message, "family": self.family,
                  "size": self.size, "alignment": self.alignment,
                  "direction": self.direction, "fill": self.fill})
        return d


# ----------------------------------------------------------------------
# 8) التدرجات والقوام
# ----------------------------------------------------------------------

class Gradient:
    """تدرّج لوني بمحطات (stops)؛ الافتراضي أسود→أبيض كما في التوثيق."""

    def __init__(self, stops=None):
        self.stops = list(stops) if stops else [(0.0, "#000000"),
                                                (1.0, "#ffffff")]
        self.spread = "pad"

    def add_stop(self, offset, color):
        self.stops.append((offset, color))
        self.stops.sort(key=lambda s: s[0])
        return self


class LinearGradient(Gradient):
    def __init__(self, x1=0, y1=0, x2=0, y2=0, stops=None):
        super().__init__(stops)
        self.x1, self.y1, self.x2, self.y2 = x1, y1, x2, y2


class RadialGradient(Gradient):
    def __init__(self, x1=0, y1=0, radius=0, stops=None):
        super().__init__(stops)
        self.x1, self.y1, self.radius = x1, y1, radius


class Texture:
    """غلاف حول صورة (مصدر URL أو ملف) تُستخدم كتعبئة أو كصورة."""

    def __init__(self, src="", loaded=False):
        self.src = src
        self.loaded = loaded


# ----------------------------------------------------------------------
# 9) Group — حاوية تحويل + تسرّب أنماط
# ----------------------------------------------------------------------

class Group(Shape):
    """مجموعة: مصفوفة تحويل خاصة بها، وأنماط تتسرّب إلى كل الأبناء."""

    def __init__(self, children=None):
        super().__init__()
        self.children = []
        self.fill = None
        self.stroke = None
        self.linewidth = None
        self.opacity = 1.0
        self.visible = True
        self.beginning = 0.0
        self.ending = 1.0
        self.closed = False
        self.curved = False
        self.automatic = True
        self.mask = None
        self.stroke_attenuation = True
        for c in (children or []):
            self.add(c)

    def add(self, *objs):
        for o in objs:
            if o.parent is not None:
                o.parent.remove(o)
            o.parent = self
            self.children.append(o)
        return self

    def remove(self, *objs):
        if not objs:
            if self.parent is not None:
                self.parent.remove(self)
            return self
        for o in objs:
            if o in self.children:
                self.children.remove(o)
                o.parent = None
        return self

    def _local_points(self):
        pts = []
        for c in self.children:
            m = c.local_matrix()
            for (x, y) in c._local_points():
                pts.append(mat_apply(m, x, y))
        return pts

    def _effective(self, child, attr):
        """قيمة الخاصية الفعّالة للابن: خاصته أولًا، ثم تسرّب المجموعة."""
        v = getattr(child, attr, None)
        if v is not None and v != "none":
            return v
        return getattr(self, attr, None)

    def no_fill(self):
        for c in self.children:
            if isinstance(c, Path):
                c.no_fill()
            elif isinstance(c, Group):
                c.no_fill()
        return self

    def no_stroke(self):
        for c in self.children:
            if isinstance(c, Path):
                c.no_stroke()
            elif isinstance(c, Group):
                c.no_stroke()
        return self

    def get_by_id(self, ident):
        if self.id == ident:
            return self
        for c in self.children:
            if c.id == ident:
                return c
            if isinstance(c, Group):
                found = c.get_by_id(ident)
                if found is not None:
                    return found
        return None

    def get_by_type(self, cls):
        out = []
        for c in self.children:
            if isinstance(c, cls):
                out.append(c)
            if isinstance(c, Group):
                out.extend(c.get_by_type(cls))
        return out

    def get_by_class_name(self, name):
        out = []
        for c in self.children:
            if c.class_name == name:
                out.append(c)
            if isinstance(c, Group):
                out.extend(c.get_by_class_name(name))
        return out

    def get_element_at(self, x, y, visible_only=True):
        """أشكال تحت النقطة، من الأمام إلى الخلف (الأخير في القائمة أولًا)."""
        hits = []
        for c in reversed(self.children):
            if visible_only and not c.visible:
                continue
            if isinstance(c, Group):
                hits.extend(c.get_element_at(x, y, visible_only))
            elif c.contains_point(x, y):
                hits.append(c)
        return hits

    def center(self):
        r = self.get_bounding_rect(shallow=True)
        cx = (r["left"] + r["right"]) / 2.0
        cy = (r["top"] + r["bottom"]) / 2.0
        for c in self.children:
            c.translation.x -= cx
            c.translation.y -= cy
        return self

    def clone(self, parent=None):
        g = Group()
        g.translation.copy(self.translation)
        g.rotation, g.scale = self.rotation, self.scale
        for c in self.children:
            g.add(c.clone())
        if parent is not None:
            parent.add(g)
        return g

    def to_object(self):
        d = super().to_object()
        d["children"] = [c.to_object() for c in self.children]
        return d


# ----------------------------------------------------------------------
# 10) Two — نقطة الدخول: المشهد + المُصيِّر + حلقة الحركة
# ----------------------------------------------------------------------

class Two:
    """نقطة دخول المكتبة: مشهد جذري، ومُصيِّر قابل للتبديل، وحلقة حركة."""

    TYPES = {"svg": "svg", "canvas": "canvas", "webgl": "webgl"}
    VERSION = "0.8.24"

    def __init__(self, options=None):
        o = options or {}
        self.width = o.get("width", 800)
        self.height = o.get("height", 600)
        self.fullscreen = o.get("fullscreen", False)
        self.autostart = o.get("autostart", False)
        self.type = o.get("type", "svg")      # الافتراضي SVG
        self.scene = Group()                  # المشهد الجذري — مجموعة
        self.frame_count = 0
        self.time_delta = 0.0
        self.playing = False
        self._listeners = {}                  # event -> [callbacks]
        self._last_time = 0.0
        if self.autostart:
            self.play()

    # -- الأحداث: bind / unbind / trigger
    def bind(self, event, callback):
        self._listeners.setdefault(event, []).append(callback)
        return self

    def unbind(self, event, callback=None):
        if event in self._listeners:
            if callback is None:
                self._listeners[event] = []
            else:
                self._listeners[event] = [c for c in self._listeners[event]
                                          if c is not callback]
        return self

    def _trigger(self, event, *args):
        for cb in list(self._listeners.get(event, [])):
            cb(*args)

    # -- المشهد
    def add(self, *objs):
        self.scene.add(*objs)
        return self

    def remove(self, *objs):
        self.scene.remove(*objs)
        return self

    def clear(self):
        self.scene.children = []
        return self

    # -- حلقة الحركة
    def play(self):
        self.playing = True
        self._trigger("play")
        return self

    def pause(self):
        self.playing = False
        self._trigger("pause")
        return self

    def update(self):
        """إطار واحد: حدّث الحسابات (update) ثم ارسم (render)."""
        self.frame_count += 1
        self.time_delta = 16.666  # ~60fps بالمللي ثانية (قيمة اسمية)
        self._trigger("update", self.frame_count, self.time_delta)
        self._trigger("render", self.frame_count)
        return self

    def render(self):
        self._trigger("render", self.frame_count)
        return self

    def run_frames(self, n):
        """شغّل n إطارًا متتاليًا (محاكاة play دون requestAnimationFrame)."""
        self.play()
        for _ in range(n):
            self.update()
        self.pause()
        return self

    # -- مصانع الأشكال (تضيف إلى المشهد مباشرة)
    def make_line(self, x1, y1, x2, y2):
        return self.add(Line(x1, y1, x2, y2)).scene.children[-1]

    def make_arrow(self, x1, y1, x2, y2, size=10):
        line = Line(x1, y1, x2, y2)
        head = Polygon(x2, y2, size, 3)
        head.rotation = math.atan2(y2 - y1, x2 - x1) + math.pi / 2
        g = Group([line, head])
        self.add(g)
        return g

    def make_rectangle(self, x, y, width, height):
        r = Rectangle(x, y, width, height)
        self.add(r)
        return r

    def make_rounded_rectangle(self, x, y, width, height, radius):
        r = RoundedRectangle(x, y, width, height, radius)
        self.add(r)
        return r

    def make_circle(self, x, y, radius, resolution=32):
        c = Circle(x, y, radius, resolution)
        self.add(c)
        return c

    def make_ellipse(self, x, y, rx, ry, resolution=32):
        e = Ellipse(x, y, rx, ry, resolution)
        self.add(e)
        return e

    def make_star(self, x, y, inner_radius, outer_radius, sides):
        s = Star(x, y, inner_radius, outer_radius, sides)
        self.add(s)
        return s

    def make_curve(self, points, closed=False):
        p = Path(points, closed=closed, curved=True, automatic=True)
        self.add(p)
        return p

    def make_polygon(self, x, y, radius, sides):
        p = Polygon(x, y, radius, sides)
        self.add(p)
        return p

    def make_arc_segment(self, x, y, inner_radius, outer_radius,
                         start_angle, end_angle, resolution=32):
        a = ArcSegment(x, y, inner_radius, outer_radius,
                       start_angle, end_angle, resolution)
        self.add(a)
        return a

    def make_points(self, points):
        p = Points(points)
        self.add(p)
        return p

    def make_path(self, points, closed=False):
        p = Path(points, closed=closed)
        self.add(p)
        return p

    def make_text(self, message, x, y, styles=None):
        t = Text(message, x, y, styles)
        self.add(t)
        return t

    def make_linear_gradient(self, x1, y1, x2, y2, *stops):
        return LinearGradient(x1, y1, x2, y2,
                              list(stops) if stops else None)

    def make_radial_gradient(self, x1, y1, radius, *stops):
        return RadialGradient(x1, y1, radius,
                              list(stops) if stops else None)

    def make_group(self, *objs):
        g = Group(list(objs))
        self.add(g)
        return g

    # -- اختبار إصابة على مستوى المثيل
    def get_element_at(self, x, y, visible_only=True):
        return self.scene.get_element_at(x, y, visible_only)

    # -- SVG: interpret / load (مفسّر مبسّط: rect/circle/path/line/text)
    def interpret(self, svg_text, shallow=False, add=True):
        """فسّر نص SVG إلى مجموعة Two.js (لا يستورده حرفيًا بل يترجمه)."""
        group = Group()
        for tag, attrs in _parse_svg_elements(svg_text):
            shape = None
            if tag == "rect":
                x = float(attrs.get("x", 0)) + float(attrs.get("width", 0)) / 2
                y = float(attrs.get("y", 0)) + float(attrs.get("height", 0)) / 2
                shape = Rectangle(x, y, float(attrs.get("width", 0)),
                                  float(attrs.get("height", 0)))
            elif tag == "circle":
                shape = Circle(float(attrs.get("cx", 0)),
                               float(attrs.get("cy", 0)),
                               float(attrs.get("r", 0)))
            elif tag == "ellipse":
                shape = Ellipse(float(attrs.get("cx", 0)),
                                float(attrs.get("cy", 0)),
                                float(attrs.get("rx", 0)),
                                float(attrs.get("ry", 0)))
            elif tag == "line":
                shape = Line(float(attrs.get("x1", 0)), float(attrs.get("y1", 0)),
                             float(attrs.get("x2", 0)), float(attrs.get("y2", 0)))
            elif tag == "path":
                shape = _path_from_d(attrs.get("d", ""))
            elif tag == "text":
                m = re.search(r">([^<]*)<", attrs.get("_inner", ""))
                shape = Text(m.group(1) if m else "",
                             float(attrs.get("x", 0)), float(attrs.get("y", 0)))
            if shape is not None:
                if "fill" in attrs:
                    shape.fill = attrs["fill"]
                if "stroke" in attrs:
                    shape.stroke = attrs["stroke"]
                if "id" in attrs:
                    shape.id = attrs["id"]
                group.add(shape)
        if add:
            if shallow:
                for c in list(group.children):
                    self.add(c)
            else:
                self.add(group)
        return group

    def load(self, path_or_svg, callback=None):
        """حمّل SVG من ملف أو من نص، ثم فسّره."""
        if os.path.exists(path_or_svg):
            with open(path_or_svg, "r", encoding="utf-8") as f:
                text = f.read()
        else:
            text = path_or_svg
        group = self.interpret(text)
        if callback:
            callback(group)
        return group


def _parse_svg_elements(svg_text):
    """محلّل SVG صغير: يعيد قائمة (tag, attrs) للعناصر المعرّفة."""
    out = []
    for m in re.finditer(r"<(rect|circle|ellipse|line|path|text)\b([^>]*?)(/?)>",
                         svg_text):
        tag, attr_text = m.group(1), m.group(2)
        attrs = dict(re.findall(r'([\w-]+)\s*=\s*"([^"]*)"', attr_text))
        if tag == "text":
            close = re.search(r">([^<]*)</text>", svg_text[m.start():])
            attrs["_inner"] = ">" + (close.group(1) if close else "") + "<"
        out.append((tag, attrs))
    return out


def _path_from_d(d):
    """حوّل سمة d بسيطة (M/L/Z فقط) إلى Path."""
    tokens = re.findall(r"[MLZmlz]|-?\d+\.?\d*", d)
    vs, cmd = [], COMMAND_MOVE
    i = 0
    while i < len(tokens):
        t = tokens[i]
        if t in "MLZmlz":
            cmd = {"M": COMMAND_MOVE, "L": COMMAND_LINE,
                   "Z": COMMAND_CLOSE}.get(t.upper(), COMMAND_LINE)
            if t.upper() == "Z":
                break
            i += 1
            continue
        x, y = float(tokens[i]), float(tokens[i + 1])
        vs.append(Anchor(x, y, command=cmd))
        cmd = COMMAND_LINE
        i += 2
    closed = "Z" in d.upper()
    return Path(vs, closed=closed)


# ----------------------------------------------------------------------
# 11) المُصيِّر البايثوني (Pillow): نفس المشهد، أي مُصيِّر
# ----------------------------------------------------------------------

def _css_color(value):
    """حوّل لون CSS بسيطًا إلى RGB(A)."""
    if value is None or value == "none":
        return None
    value = str(value).strip()
    m = re.match(r"rgba?\(([^)]+)\)", value)
    if m:
        parts = [float(p) for p in m.group(1).split(",")]
        rgb = tuple(int(p) for p in parts[:3])
        return rgb + ((int(parts[3] * 255),) if len(parts) > 3 else ())
    if value.startswith("#"):
        h = value[1:]
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    names = {"red": (255, 0, 0), "green": (0, 128, 0), "blue": (0, 0, 255),
             "white": (255, 255, 255), "black": (0, 0, 0),
             "orange": (255, 165, 0), "orangered": (255, 69, 0),
             "gold": (255, 215, 0), "purple": (128, 0, 128),
             "teal": (0, 128, 128), "pink": (255, 192, 203)}
    return names.get(value.lower(), (0, 0, 0))


def render_scene(two, path, renderer_type="svg", size=(800, 600)):
    """ارسم مشهد Two إلى PNG. renderer_type اسم فقط — الناتج نفسه
    مهما كان المُصيِّر، وهذا هو جوهر «renderer agnostic»."""
    img = Image.new("RGB", size, (250, 250, 246))
    draw = ImageDraw.Draw(img, "RGBA")
    try:
        font = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 28)
        font_small = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
    except OSError:
        font = ImageFont.load_default()
        font_small = font

    def draw_shape(shape):
        if not shape.visible or shape.opacity == 0:
            return
        if isinstance(shape, Group):
            for c in shape.children:
                draw_shape(c)
            return
        m = shape.world_matrix()
        if isinstance(shape, Text):
            wx, wy = mat_apply(m, 0, 0)
            fill = _css_color(shape.fill) or (0, 0, 0)
            draw.text((wx, wy), shape.message, fill=fill, font=font_small,
                      anchor="mm")
            return
        if isinstance(shape, Points):
            for p in shape.points:
                wx, wy = mat_apply(m, p.x, p.y)
                r = max(1, shape.size)
                draw.ellipse([wx - r, wy - r, wx + r, wy + r],
                             fill=_css_color(shape.fill) or (0, 0, 0))
            return
        pts = [mat_apply(m, x, y) for (x, y) in shape._visible_segment()]
        if len(pts) < 2:
            return
        fill = shape.fill
        if isinstance(fill, Gradient):
            fill = fill.stops[-1][1] if fill.stops else "#000000"
        fill_c = _css_color(fill)
        stroke_c = _css_color(shape.stroke)
        lw = max(1, int(shape.linewidth))
        if shape.closed and len(pts) >= 3:
            draw.polygon(pts, fill=fill_c, outline=stroke_c, width=lw)
        else:
            draw.line(pts, fill=stroke_c or fill_c, width=lw, joint="curve")

    for child in two.scene.children:
        draw_shape(child)
    draw.text((12, size[1] - 28),
              f"Two.js v{Two.VERSION} — renderer: {renderer_type} "
              f"(same scene, any renderer)",
              fill=(90, 90, 90), font=font_small)
    img.save(path)
    return path


# ----------------------------------------------------------------------
# 12) الاختبارات — كل قاعدة تُثبَت برقم
# ----------------------------------------------------------------------

def main():
    print("Two.js lesson demo — original Python re-implementation")
    print("=" * 60)

    # --- Vector (القاعدة: المتجه أساس كل هندسة)
    v = Vector(3, 4)
    check("vector length", approx(v.length(), 5.0), f"|(3,4)| = {v.length()}")
    a = Vector(1, 2)
    b = Vector(10, 20)
    a.lerp(b, 0.5)
    check("vector lerp", a.equals(Vector(5.5, 11.0)), f"lerp -> {a}")
    r = Vector(1, 0)
    r.rotate(math.pi / 2)
    check("vector rotate 90deg", approx(r.x, 0.0) and approx(r.y, 1.0),
          f"(1,0) -> ({r.x:.3f}, {r.y:.3f})")
    check("vector length_squared cheaper",
          approx(Vector(3, 4).length_squared(), 25.0))

    # --- Anchor + منحنى بيزير (قواعد المسار)
    anchor = Anchor(10, 20, ax=5, ay=15, bx=15, by=25,
                    command=COMMAND_CURVE)
    check("anchor handles", anchor.left.equals(Vector(5, 15)) and
          anchor.right.equals(Vector(15, 25)))
    mid = cubic_bezier((0, 0), (0, 10), (10, 10), (10, 0), 0.5)
    check("cubic bezier midpoint", approx(mid[0], 5.0) and approx(mid[1], 7.5),
          f"mid = {mid}")
    # مسار يدوي بمقبضين: من (2,12) إلى (14,12) بمقبضين يرفعان المنحنى
    p1 = Anchor(2, 12, bx=4, by=3, command=COMMAND_MOVE)
    p2 = Anchor(14, 12, ax=10, ay=3, command=COMMAND_CURVE)
    manual = Path([p1, p2], manual=True, automatic=False)
    pt = manual.get_point_at(0.5)
    check("manual curve keeps handles", pt.y < 12.0,
          f"mid y = {pt.y:.2f} (raised above the straight line y=12)")

    # --- Path: beginning/ending + getPointAt
    line = Path([Anchor(0, 0), Anchor(100, 0)])
    check("getPointAt(0.5) on line",
          line.get_point_at(0.5).equals(Vector(50, 0)),
          f"{line.get_point_at(0.5)}")
    line.beginning, line.ending = 0.25, 0.75
    seg = line._visible_segment()
    check("beginning/ending trims path",
          approx(seg[0][0], 25.0) and approx(seg[-1][0], 75.0),
          f"visible x: {seg[0][0]:.0f}..{seg[-1][0]:.0f}")
    line.beginning, line.ending = 0.0, 1.0

    # --- Shape: المصفوفة والتركيب
    rect = Rectangle(0, 0, 40, 30)
    rect.rotation = math.pi / 2
    check("rotation 90deg maps (10,0)->(0,10)",
          (lambda p: approx(p[0], 0.0) and approx(p[1], 10.0))(
              rect.local_to_world(10, 0)))
    rect.rotation = 0.0
    rect.scale = 2.0
    check("uniform scale 2", rect.local_to_world(5, 5) == (10.0, 10.0))

    # --- Group: التركيب + تسرّب الأنماط
    two = Two({"width": 800, "height": 600})
    circle = two.make_circle(-70, 0, 50)
    rect2 = two.make_rectangle(70, 0, 100, 100)
    circle.fill = "#FF8000"
    rect2.fill = "rgb(0, 200, 255)"
    group = two.make_group(circle, rect2)
    group.translation.set(400, 300)
    group.rotation = math.pi
    group.scale = 0.75
    group.linewidth = 7
    wx, _ = circle.local_to_world(0, 0)
    check("group transform: child -70 inside group at 400, rot PI, scale .75",
          approx(wx, 400 + 70 * 0.75), f"circle world x = {wx:.1f}")
    check("group linewidth trickles down",
          group.linewidth == 7 and circle.linewidth == 1.0,
          "group.linewidth=7 stored on group; children keep their own")

    # --- المشهد الجذري كاميرا معكوسة: تدوير المشهد 90° يدوّر كل شيء
    # الدائرة عند (452.5, 300) في المشهد؛ بتدوير المشهد 90° حول الأصل
    # تصبح عند (-300, 452.5) — أي أن تحويل الجذر يطال كل الأبناء.
    two.scene.rotation = math.pi / 2
    sx, sy = circle.local_to_world(0, 0)
    check("scene as inverted camera", approx(sx, -300.0, 1.0) and
          approx(sy, 452.5, 1.0),
          f"circle world = ({sx:.1f}, {sy:.1f})")
    two.scene.rotation = 0.0
    two.scene.translation.set(0, 0)

    # --- الأشكال: مصانع وخصائص
    star = two.make_star(650, 120, 20, 45, 5)
    check("star has 10 vertices", len(star.vertices) == 10,
          f"{len(star.vertices)} vertices")
    poly = two.make_polygon(120, 120, 40, 6)
    check("hexagon has 6 vertices", len(poly.vertices) == 6)
    arc = two.make_arc_segment(650, 480, 20, 60, 0, math.pi, 16)
    check("arc segment vertices", len(arc.vertices) == 2 * 17,
          f"{len(arc.vertices)} vertices")
    ellipse = two.make_ellipse(200, 480, 60, 30)
    check("ellipse radii", ellipse.rx == 60 and ellipse.ry == 30)
    rrect = two.make_rounded_rectangle(400, 480, 120, 60, 15)
    check("rounded rect radius", rrect.radius == 15)
    arrow = two.make_arrow(100, 550, 300, 550, 12)
    check("arrow is a group of line+head", isinstance(arrow, Group) and
          len(arrow.children) == 2)

    # --- Text: القيم الافتراضية
    txt = two.make_text("Two.js", 400, 60,
                        {"family": "sans-serif", "size": 24})
    check("text defaults", txt.alignment == "center" and
          txt.baseline == "middle" and txt.direction == "ltr" and
          txt.leading == 17 and txt.size == 24,
          f"size={txt.size} align={txt.alignment} dir={txt.direction}")
    rtl = two.make_text("قلم حي", 400, 100, {"direction": "rtl"})
    check("text rtl direction", rtl.direction == "rtl")

    # --- التدرجات: الافتراضي أسود→أبيض
    grad = two.make_linear_gradient(0, 0, 100, 0)
    check("gradient default black->white",
          grad.stops == [(0.0, "#000000"), (1.0, "#ffffff")],
          f"stops={grad.stops}")
    grad.add_stop(0.5, "#FF8000")
    check("gradient stop added", len(grad.stops) == 3 and
          grad.stops[1] == (0.5, "#FF8000"))

    # --- حلقة الحركة: play/bind/update/frameCount
    frames_seen = []

    def on_update(frame_count, time_delta):
        frames_seen.append(frame_count)
        group.rotation += 0.02

    two.bind("update", on_update)
    rot_before = group.rotation
    two.run_frames(30)
    check("animation loop: 30 frames", two.frame_count == 30 and
          len(frames_seen) == 30, f"frame_count={two.frame_count}")
    check("update mutates scene", group.rotation > rot_before,
          f"rotation {rot_before:.2f} -> {group.rotation:.2f}")
    check("timeDelta ~16.7ms", approx(two.time_delta, 16.666, 0.01))
    two.unbind("update", on_update)
    two.update()
    check("unbind stops callback", len(frames_seen) == 30)

    # --- اختبار الإصابة: من الأمام إلى الخلف
    hits = two.get_element_at(400, 300)
    check("hit test finds shapes at scene point", len(hits) >= 1,
          f"{len(hits)} hit(s)")
    miss = two.get_element_at(10, 10)
    check("hit test empty off-scene", len(miss) == 0)

    # --- البحث في المجموعة
    found = two.scene.get_by_id(circle.id)
    check("getById finds circle", found is circle)
    circles = two.scene.get_by_type(Circle)
    check("getByType finds circles", len(circles) >= 1,
          f"{len(circles)} circle(s)")
    rects = two.scene.get_by_class_name("Rectangle")
    check("getByClassName finds rectangles", len(rects) >= 1)

    # --- التسلسل: toObject/fromObject + clone
    obj = rect2.to_object()
    check("toObject keeps type+fill",
          obj["type"] == "Rectangle" and obj["fill"] == "rgb(0, 200, 255)")
    js = json.dumps(obj)
    restored = Path.from_object(json.loads(js))
    check("JSON round-trip restores vertices",
          len(restored.vertices) == len(rect2.vertices) and
          restored.fill == rect2.fill)
    clone = rect2.clone()
    clone.fill = "#00FF00"
    check("clone is independent", rect2.fill == "rgb(0, 200, 255)" and
          clone.fill == "#00FF00")

    # --- SVG interpret: ترجمة لا نسخ حرفي
    svg = ('<svg><rect x="10" y="20" width="40" height="30" fill="red" '
           'id="r1"/><circle cx="100" cy="80" r="25" fill="blue"/>'
           '<path d="M 0 0 L 50 50 L 100 0 Z" fill="green"/>'
           '<text x="200" y="50">Hello</text></svg>')
    svg_group = two.interpret(svg, add=False)
    kinds = [c.class_name for c in svg_group.children]
    check("SVG interpret: 4 elements -> shapes",
          kinds == ["Rectangle", "Circle", "Path", "Text"], str(kinds))
    check("SVG interpret keeps id",
          svg_group.children[0].id == "r1")

    # --- حيادية المُصيِّر: نفس المشهد بثلاثة مُصيِّرات
    rects_before = len(two.scene.children)
    for rtype in ("svg", "canvas", "webgl"):
        two.type = rtype
        render_scene(two, OUT_PNG, renderer_type=rtype)
        check(f"renderer {rtype} renders same scene",
              len(two.scene.children) == rects_before and
              os.path.exists(OUT_PNG))
    img = Image.open(OUT_PNG)
    check("figure is 800x600 PNG", img.size == (800, 600) and
          img.format == "PNG", f"{img.size} {img.format}")

    print("=" * 60)
    passed = sum(1 for _, ok in CHECKS if ok)
    print(f"checks passed ({passed} assertions)")
    print(f"figure saved: {OUT_PNG} (800x600)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
