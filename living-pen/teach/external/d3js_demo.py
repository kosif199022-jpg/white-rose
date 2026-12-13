#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
d3js_demo.py — إعادة تنفيذ مصغّرة، بكود أصلي، لأفكار D3.js الأساسية:
  * ربط البيانات (data join): enter / update / exit مع مفتاح
  * المقاييس (scales): خطي، نطاقي (band)، ترتيبي للألوان، مع ticks
  * مولّدات الأشكال: خط (polyline + منحنى Catmull-Rom)، قوس/فطيرة (pie)
  * الانتقالات (transitions): استيفاء أرقام وألوان مع easing
  * تخطيط هرمي: شجرة (x حسب ترتيب الأوراق، y حسب العمق)
  * محاكاة قوى مصغّرة: نوابض روابط + تنافر + تمركز (Verlet مبسّط)
  * إسقاط جغرافي: Mercator الكروي
  * المخرج: ملف SVG فيه رسم أعمدة + خط + محاور، مولَّد من الربط والمقاييس.

لا يحتوي هذا الملف على أي كود منسوخ من D3.js؛ الأفكار فقط أُعيد بناؤها.
يعمل بالمكتبة القياسية فقط.
"""

import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SVG_OUT = os.path.join(HERE, "d3js-demo.svg")


# ---------------------------------------------------------------- scales
class LinearScale:
    """مقياس خطي: domain (بيانات) -> range (بكسلات)، مع invert وticks."""

    def __init__(self, domain, range_):
        assert len(domain) == 2 and len(range_) == 2
        assert domain[0] != domain[1], "domain must have non-zero span"
        self.domain = (float(domain[0]), float(domain[1]))
        self.range = (float(range_[0]), float(range_[1]))

    def __call__(self, v):
        d0, d1 = self.domain
        r0, r1 = self.range
        return r0 + (float(v) - d0) / (d1 - d0) * (r1 - r0)

    def invert(self, p):
        d0, d1 = self.domain
        r0, r1 = self.range
        return d0 + (float(p) - r0) / (r1 - r0) * (d1 - d0)

    def ticks(self, count=5):
        """خطوات 'لطيفة' (1/2/5 × 10^n) تغطي المجال، مثل d3 ticks."""
        d0, d1 = self.domain
        span = d1 - d0
        step0 = span / max(count, 1)
        mag = 10 ** math.floor(math.log10(step0))
        for mult in (1, 2, 5, 10):
            if mult * mag >= step0:
                step = mult * mag
                break
        start = math.ceil(d0 / step) * step
        out, t = [], start
        while t <= d1 + 1e-9:
            out.append(round(t, 10))
            t += step
        return out

    def nice(self):
        d0, d1 = self.domain
        ticks = self.ticks(5)
        if ticks:
            self.domain = (min(d0, ticks[0]), max(d1, ticks[-1]))
        return self


class BandScale:
    """مقياس نطاقي: فئات -> مواضع أعمدة متساوية مع padding."""

    def __init__(self, domain, range_, padding=0.1):
        self.domain = list(domain)
        self.range = (float(range_[0]), float(range_[1]))
        self.padding = float(padding)
        n = len(self.domain)
        total = self.range[1] - self.range[0]
        step = total / n if n else 0
        self.bandwidth = step * (1 - self.padding)
        self._pos = {
            cat: self.range[0] + i * step + step * self.padding / 2
            for i, cat in enumerate(self.domain)
        }

    def __call__(self, cat):
        return self._pos[cat]


class OrdinalScale:
    """مقياس ترتيبي: فئة -> قيمة (لون مثلًا)، يعيد الدوران عند النفاد."""

    def __init__(self, domain, range_):
        self.domain = list(domain)
        self.range = list(range_)
        self._map = {c: self.range[i % len(self.range)]
                     for i, c in enumerate(self.domain)}

    def __call__(self, cat):
        if cat not in self._map:
            self._map[cat] = self.range[len(self._map) % len(self.range)]
        return self._map[cat]


# ------------------------------------------------------------- data join
class Element:
    """عنصر SVG مبسّط: وسم + سمات + بيانات مربوطة."""

    def __init__(self, tag, key=None, datum=None):
        self.tag, self.key, self.datum = tag, key, datum
        self.attrs = {}

    def set(self, name, value):
        self.attrs[name] = value
        return self

    def to_svg(self):
        a = " ".join(f'{k}="{v}"' for k, v in self.attrs.items())
        return f"<{self.tag} {a}/>"


class DataJoin:
    """ربط بيانات بمجموعة عناصر موجودة، بمفتاح (أو بالفهرس)."""

    def __init__(self, elements):
        self.elements = list(elements)  # العناصر الحالية

    def join(self, data, key=None):
        keyfn = key or (lambda d, i: i)
        old = {keyfn(e.datum, i): e for i, e in enumerate(self.elements)
               if e.datum is not None}
        update, enter = [], []
        seen = set()
        for i, d in enumerate(data):
            k = keyfn(d, i)
            if k in old and k not in seen:
                e = old[k]
                e.datum = d
                update.append(e)
                seen.add(k)
            else:
                enter.append(Element("rect", key=k, datum=d))
        exit_ = [e for k, e in old.items() if k not in seen]
        return {"enter": enter, "update": update, "exit": exit_}


# ---------------------------------------------------------------- shapes
def line_path(points, curve=None):
    """مسار SVG من نقاط (x, y). curve='catmull-rom' يحوّلها لمنحنى ناعم."""
    if not points:
        return ""
    if curve == "catmull-rom" and len(points) >= 3:
        pts = [points[0]] + list(points) + [points[-1]]
        d = [f"M {pts[1][0]:.2f} {pts[1][1]:.2f}"]
        for i in range(1, len(pts) - 2):
            p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
            c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
            c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
            d.append(f"C {c1[0]:.2f} {c1[1]:.2f} {c2[0]:.2f} {c2[1]:.2f} "
                     f"{p2[0]:.2f} {p2[1]:.2f}")
        return " ".join(d)
    d = [f"M {points[0][0]:.2f} {points[0][1]:.2f}"]
    d += [f"L {x:.2f} {y:.2f}" for x, y in points[1:]]
    return " ".join(d)


def pie_slices(values):
    """زوايا الفطيرة: كل قيمة -> (start, end) بالراديان، من -90 درجة."""
    total = sum(values)
    assert total > 0
    out, a = [], -math.pi / 2
    for v in values:
        span = v / total * 2 * math.pi
        out.append((a, a + span))
        a += span
    return out


def arc_path(cx, cy, r0, r1, a0, a1):
    """مسار قطاع حلقي (donut slice) بين زاويتين."""
    large = 1 if (a1 - a0) > math.pi else 0
    x0, y0 = cx + r1 * math.cos(a0), cy + r1 * math.sin(a0)
    x1, y1 = cx + r1 * math.cos(a1), cy + r1 * math.sin(a1)
    x2, y2 = cx + r0 * math.cos(a1), cy + r0 * math.sin(a1)
    x3, y3 = cx + r0 * math.cos(a0), cy + r0 * math.sin(a0)
    return (f"M {x0:.2f} {y0:.2f} A {r1:.2f} {r1:.2f} 0 {large} 1 {x1:.2f} {y1:.2f} "
            f"L {x2:.2f} {y2:.2f} A {r0:.2f} {r0:.2f} 0 {large} 0 {x3:.2f} {y3:.2f} Z")


# ----------------------------------------------------------- transitions
def ease_cubic_in_out(t):
    return 4 * t ** 3 if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2


def interpolate_number(a, b, t):
    return a + (b - a) * t


def interpolate_color(c1, c2, t):
    """استيفاء لونين hex عبر RGB (تبسيط لـ d3-interpolate)."""
    def parse(c):
        c = c.lstrip("#")
        return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    r = round(interpolate_number(parse(c1)[0], parse(c2)[0], t))
    g = round(interpolate_number(parse(c1)[1], parse(c2)[1], t))
    b = round(interpolate_number(parse(c1)[2], parse(c2)[2], t))
    return f"#{r:02x}{g:02x}{b:02x}"


def transition_frames(start, end, steps=5, ease=ease_cubic_in_out):
    """قيم وسيطة لانتقال رقمي (ما تحسبه d3-transition لكل إطار)."""
    return [interpolate_number(start, end, ease(i / steps))
            for i in range(steps + 1)]


# -------------------------------------------------------------- hierarchy
def tree_layout(root, width, height):
    """تخطيط شجرة بسيط: x حسب ترتيب الأوراق، y حسب العمق.

    root: dict فيه 'name' و'children' (اختياري). يعيد {name: (x, y)}.
    """
    leaves = []

    def collect(node):
        if not node.get("children"):
            leaves.append(node)
        else:
            for c in node["children"]:
                collect(c)

    collect(root)
    n = len(leaves)
    pos = {}

    def place(node, depth):
        if not node.get("children"):
            x = (leaves.index(node) + 0.5) * width / n
        else:
            for c in node["children"]:
                place(c, depth + 1)
            xs = [pos[c["name"]][0] for c in node["children"]]
            x = sum(xs) / len(xs)
        pos[node["name"]] = (x, depth * height)

    place(root, 0)
    return pos


# ------------------------------------------------------------------ force
def force_simulation(nodes, links, ticks=200):
    """محاكاة قوى مصغّرة (Verlet مبسّط): نوابض للروابط + تنافر + تمركز.

    nodes: [{'id', 'x', 'y'}]، links: [(i, j, rest_length)].
    """
    for n in nodes:
        n.setdefault("vx", 0.0)
        n.setdefault("vy", 0.0)
    cx = sum(n["x"] for n in nodes) / len(nodes)
    cy = sum(n["y"] for n in nodes) / len(nodes)
    for _ in range(ticks):
        for i, a in enumerate(nodes):
            for b in nodes[i + 1:]:
                dx, dy = a["x"] - b["x"], a["y"] - b["y"]
                dist = math.hypot(dx, dy) or 0.01
                f = 400.0 / (dist * dist)  # تنافر يضعف مع مربع المسافة
                a["vx"] += dx / dist * f
                a["vy"] += dy / dist * f
                b["vx"] -= dx / dist * f
                b["vy"] -= dy / dist * f
        for i, j, rest in links:
            a, b = nodes[i], nodes[j]
            dx, dy = b["x"] - a["x"], b["y"] - a["y"]
            dist = math.hypot(dx, dy) or 0.01
            f = (dist - rest) * 0.02  # نابض يسحب نحو الطول الطبيعي
            a["vx"] += dx / dist * f
            a["vy"] += dy / dist * f
            b["vx"] -= dx / dist * f
            b["vy"] -= dy / dist * f
        for n in nodes:
            n["vx"] += (cx - n["x"]) * 0.001  # تمركز ضعيف
            n["vy"] += (cy - n["y"]) * 0.001
            n["vx"] *= 0.9  # احتكاك (velocity decay)
            n["vy"] *= 0.9
            n["x"] += n["vx"]
            n["y"] += n["vy"]
    return nodes


# -------------------------------------------------------------------- geo
def mercator(lon_deg, lat_deg):
    """إسقاط Mercator الكروي (بالراديان)، كما في صيغة d3-geo التوثيقية."""
    lam = math.radians(lon_deg)
    phi = math.radians(lat_deg)
    return (lam, math.log(math.tan(math.pi / 4 + phi / 2)))


# ------------------------------------------------------------ build the SVG
def build_chart():
    data = [  # (شهر، قيمة)
        ("Jan", 12), ("Feb", 19), ("Mar", 9), ("Apr", 24),
        ("May", 17), ("Jun", 28),
    ]
    W, H, M = 640, 360, {"top": 30, "right": 20, "bottom": 40, "left": 50}
    inner_w = W - M["left"] - M["right"]
    inner_h = H - M["top"] - M["bottom"]

    x = BandScale([c for c, _ in data], (0, inner_w), padding=0.2)
    y = LinearScale((0, max(v for _, v in data)), (inner_h, 0)).nice()
    color = OrdinalScale([c for c, _ in data],
                         ["#1f77b4", "#ff7f0e", "#2ca02c",
                          "#d62728", "#9467bd", "#8c564b"])

    # ربط البيانات: لا عناصر سابقة -> الكل enter
    join = DataJoin([]).join(
        [{"cat": c, "val": v} for c, v in data],
        key=lambda d, i: d["cat"])
    assert len(join["enter"]) == 6 and not join["update"] and not join["exit"]

    # تحديث ثانٍ: قيمة تتغير، فئة تُحذف، فئة جديدة تدخل
    existing = [e.set("tag", "rect") for e in join["enter"]]
    for e in existing:
        e.tag = "rect"
    second = DataJoin(existing).join(
        [{"cat": "Jan", "val": 15}, {"cat": "Feb", "val": 19},
         {"cat": "Mar", "val": 11}, {"cat": "Apr", "val": 24},
         {"cat": "May", "val": 17}, {"cat": "Jul", "val": 22}],
        key=lambda d, i: d["cat"])
    assert len(second["update"]) == 5  # Jan..May بقيت
    assert len(second["enter"]) == 1   # Jul جديدة
    assert len(second["exit"]) == 1    # Jun خرجت

    bars = []
    for e in join["enter"]:
        d = e.datum
        bx = M["left"] + x(d["cat"])
        by = M["top"] + y(d["val"])
        e.set("x", f"{bx:.1f}").set("y", f"{by:.1f}") \
         .set("width", f"{x.bandwidth:.1f}") \
         .set("height", f"{inner_h - y(d['val']):.1f}") \
         .set("fill", color(d["cat"]))
        bars.append(e.to_svg())

    pts = [(M["left"] + x(c) + x.bandwidth / 2, M["top"] + y(v))
           for c, v in data]
    line_d = line_path(pts, curve="catmull-rom")

    # المحاور: ticks من المقياس الخطي + تسميات الفئات
    axis = [f'<line x1="{M["left"]}" y1="{M["top"] + inner_h}" '
            f'x2="{M["left"] + inner_w}" y2="{M["top"] + inner_h}" stroke="#333"/>']
    for t in y.ticks(5):
        yy = M["top"] + y(t)
        axis.append(
            f'<line x1="{M["left"]}" y1="{yy:.1f}" '
            f'x2="{M["left"] + inner_w}" y2="{yy:.1f}" stroke="#ddd"/>'
            f'<text x="{M["left"] - 6}" y="{yy + 4:.1f}" font-size="11" '
            f'text-anchor="end">{t:g}</text>')
    for c, _ in data:
        axis.append(
            f'<text x="{M["left"] + x(c) + x.bandwidth / 2:.1f}" '
            f'y="{M["top"] + inner_h + 16}" font-size="11" '
            f'text-anchor="middle">{c}</text>')

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
        f'viewBox="0 0 {W} {H}">\n'
        f'<rect width="{W}" height="{H}" fill="white"/>\n'
        + "\n".join(axis) + "\n" + "\n".join(bars) + "\n"
        + f'<path d="{line_d}" fill="none" stroke="#111" stroke-width="2"/>\n'
        + "".join(
            f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4" fill="#111"/>'
            for px, py in pts)
        + "\n</svg>\n")
    with open(SVG_OUT, "w", encoding="utf-8") as f:
        f.write(svg)
    return svg


# ------------------------------------------------------------------- checks
def main():
    # 1) المقياس الخطي: تعيين وعكس وticks
    s = LinearScale((0, 100), (0, 500))
    assert s(0) == 0 and s(50) == 250 and s(100) == 500
    assert abs(s.invert(250) - 50) < 1e-9
    assert s.ticks(5) == [0, 20, 40, 60, 80, 100], s.ticks(5)
    print("linear scale: 0->0, 50->250, 100->500; invert(250)=50; "
          f"ticks={s.ticks(5)}")

    # 2) المقياس النطاقي: أعمدة متساوية لا تتداخل
    b = BandScale(["a", "b", "c"], (0, 300), padding=0.1)
    assert b("a") < b("b") < b("c")
    assert abs((b("b") - b("a")) - 100) < 1e-9
    assert b.bandwidth == 90
    print(f"band scale: a={b('a'):.1f} b={b('b'):.1f} c={b('c'):.1f} "
          f"bandwidth={b.bandwidth}")

    # 3) ربط البيانات بالمفتاح: تحديث يحفظ الهوية، دخول وخروج صحيحان
    dj = DataJoin([Element("rect", datum={"id": "x", "v": 1}),
                   Element("rect", datum={"id": "y", "v": 2})])
    r = dj.join([{"id": "y", "v": 20}, {"id": "z", "v": 30}],
                key=lambda d, i: d["id"])
    assert len(r["update"]) == 1 and r["update"][0].datum["id"] == "y"
    assert len(r["enter"]) == 1 and r["enter"][0].datum["id"] == "z"
    assert len(r["exit"]) == 1 and r["exit"][0].datum["id"] == "x"
    print("data join by key: update=['y'] enter=['z'] exit=['x'] "
          "(identity preserved, no re-creation)")

    # 4) المسارات: خط مستقيم ومنحنى وفطيرة
    lp = line_path([(0, 0), (10, 10), (20, 0)])
    assert lp.startswith("M 0.00 0.00 L 10.00 10.00")
    cp = line_path([(0, 0), (10, 10), (20, 0), (30, 5)], curve="catmull-rom")
    assert " C " in cp and cp.count("C") == 3
    slices = pie_slices([1, 1, 2])
    assert abs((slices[2][1] - slices[2][0]) - math.pi) < 1e-9  # النصف
    ap = arc_path(100, 100, 40, 80, *slices[0])
    assert ap.startswith("M ") and ap.endswith(" Z")
    print(f"line: {lp}")
    print(f"catmull-rom: {cp[:80]}...")
    print(f"pie slices (rad): {[(round(a, 2), round(b, 2)) for a, b in slices]}")
    print(f"arc: {ap[:70]}...")

    # 5) الانتقالات: easing واستيفاء لون
    fr = transition_frames(0, 100, steps=4)
    assert fr[0] == 0 and fr[-1] == 100
    assert fr[1] < 25 < fr[3]  # cubic in-out: بطيء في الطرفين
    assert interpolate_color("#000000", "#ffffff", 0.5) == "#808080"
    print(f"transition 0->100 (cubic in-out): {[round(v, 1) for v in fr]}")
    print("color #000000 -> #ffffff at t=0.5:",
          interpolate_color("#000000", "#ffffff", 0.5))

    # 6) الشجرة: الأب في منتصف أبنائه، والعمق يحدد y
    tree = {"name": "root", "children": [
        {"name": "a", "children": [{"name": "a1"}, {"name": "a2"}]},
        {"name": "b", "children": [{"name": "b1"}]},
    ]}
    pos = tree_layout(tree, 300, 100)
    assert pos["a1"][0] < pos["a2"][0] < pos["b1"][0]
    assert abs(pos["a"][0] - (pos["a1"][0] + pos["a2"][0]) / 2) < 1e-9
    assert pos["root"][1] == 0 and pos["a1"][1] == 200
    print(f"tree: { {k: (round(v[0], 1), v[1]) for k, v in pos.items()} }")

    # 7) القوى: عقدتان مرتبطتان تقتربان من طول الرابط
    nodes = [{"id": 0, "x": 0.0, "y": 0.0}, {"id": 1, "x": 200.0, "y": 0.0}]
    force_simulation(nodes, [(0, 1, 60.0)], ticks=300)
    d = math.hypot(nodes[0]["x"] - nodes[1]["x"],
                   nodes[0]["y"] - nodes[1]["y"])
    assert 30 < d < 120, d  # اقتربتا كثيرًا من 60 دون انهيار
    print(f"force: link 200 -> {d:.1f} (rest length 60)")

    # 8) Mercator: خط الاستواء y=0، والقطب الشمالي موجب
    mx, my = mercator(0, 0)
    assert abs(mx) < 1e-9 and abs(my) < 1e-9, mercator(0, 0)
    assert mercator(0, 45)[1] > 0
    assert abs(mercator(180, 0)[0] - math.pi) < 1e-9
    print(f"mercator(0,0)={mercator(0, 0)} mercator(0,45)="
          f"({mercator(0, 45)[0]:.2f}, {mercator(0, 45)[1]:.2f})")

    # 9) بناء الرسم الكامل
    svg = build_chart()
    assert svg.count("<rect") >= 6  # 6 أعمدة (+ خلفية)
    assert "<path" in svg and svg.count("<circle") == 6
    assert os.path.getsize(SVG_OUT) > 1000
    print(f"chart written: {SVG_OUT} ({os.path.getsize(SVG_OUT)} bytes, "
          f"6 bars + line + axes)")

    print("checks passed")


if __name__ == "__main__":
    main()
