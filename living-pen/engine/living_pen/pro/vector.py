"""SVG in and out: read the paths of an SVG as pen strokes, and write pressure strokes as SVG.

Import covers <path> (all commands, absolute and relative: M L H V C S Q T A Z), <line>,
<polyline>, <polygon>, <rect>, <circle>, <ellipse>, nested <g> with transform (matrix,
translate, scale, rotate, skewX, skewY), viewBox, and stroke / fill colours given as #rgb,
#rrggbb, rgb() or a basic colour name. Not covered: CSS stylesheets, <use>, text, gradients,
clip paths. Input is bounded and DTDs / entities are refused.

Export writes each stroke as a filled outline whose width follows the pressure, so the SVG
keeps the thick-and-thin of the pen in any vector program (Inkscape, Illustrator, Figma).
"""
from __future__ import annotations

import math
import re
import xml.etree.ElementTree as ET

import numpy as np

MAX_SVG = 4_000_000
_NUM = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")
_TOK = re.compile(r"([MmLlHhVvCcSsQqTtAaZz])|([-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?)")
_NAMED = {"black": (0, 0, 0), "white": (255, 255, 255), "red": (255, 0, 0), "green": (0, 128, 0),
          "blue": (0, 0, 255), "yellow": (255, 255, 0), "gray": (128, 128, 128), "grey": (128, 128, 128),
          "orange": (255, 165, 0), "purple": (128, 0, 128), "brown": (165, 42, 42), "pink": (255, 192, 203),
          "cyan": (0, 255, 255), "magenta": (255, 0, 255), "navy": (0, 0, 128), "gold": (255, 215, 0)}


def parse_color(value):
    """(r, g, b) or None for none / unknown."""
    if not value:
        return None
    v = value.strip().lower()
    if v in ("none", "transparent"):
        return None
    if v.startswith("#"):
        hx = v[1:]
        if len(hx) == 3:
            hx = "".join(c * 2 for c in hx)
        if len(hx) >= 6 and all(c in "0123456789abcdef" for c in hx[:6]):
            return tuple(int(hx[i:i + 2], 16) for i in (0, 2, 4))
        return None
    if v.startswith("rgb"):
        n = _NUM.findall(v)
        if len(n) >= 3:
            pct = "%" in v
            return tuple(int(max(0, min(255, round(float(x) * (2.55 if pct else 1))))) for x in n[:3])
    return _NAMED.get(v)


def _cubic(p0, p1, p2, p3, tol):
    n = int(min(64, max(4, math.ceil(math.sqrt((np.linalg.norm(p1 - p0) + np.linalg.norm(p2 - p1)
                                                 + np.linalg.norm(p3 - p2)) / max(tol, 0.05))))))
    t = np.linspace(0, 1, n + 1)[1:, None]
    return ((1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3).tolist()


def _arc(p0, rx, ry, phi, large, sweep, p1, tol):
    """SVG elliptical arc (endpoint form) to points, after the SVG 1.1 implementation notes F.6."""
    if rx == 0 or ry == 0 or np.allclose(p0, p1):
        return [p1.tolist()]
    rx, ry, phi = abs(rx), abs(ry), math.radians(phi)
    c, s = math.cos(phi), math.sin(phi)
    dx, dy = (p0 - p1) / 2
    x1, y1 = c * dx + s * dy, -s * dx + c * dy
    lam = (x1 / rx) ** 2 + (y1 / ry) ** 2
    if lam > 1:
        rx, ry = rx * math.sqrt(lam), ry * math.sqrt(lam)
    num = max(0.0, rx * rx * ry * ry - rx * rx * y1 * y1 - ry * ry * x1 * x1)
    k = math.sqrt(num / (rx * rx * y1 * y1 + ry * ry * x1 * x1)) * (-1 if large == sweep else 1)
    cx1, cy1 = k * rx * y1 / ry, -k * ry * x1 / rx
    cx, cy = c * cx1 - s * cy1 + (p0[0] + p1[0]) / 2, s * cx1 + c * cy1 + (p0[1] + p1[1]) / 2
    a0 = math.atan2((y1 - cy1) / ry, (x1 - cx1) / rx)
    a1 = math.atan2((-y1 - cy1) / ry, (-x1 - cx1) / rx)
    da = (a1 - a0) % (2 * math.pi)
    if not sweep:
        da -= 2 * math.pi
    if abs(da) < 1e-12:
        da = 2 * math.pi if sweep else -2 * math.pi
    n = int(min(128, max(4, math.ceil(abs(da) * math.sqrt(max(rx, ry) / max(tol, 0.05)) / 1.2))))
    t = a0 + da * np.linspace(0, 1, n + 1)[1:]
    x, y = rx * np.cos(t), ry * np.sin(t)
    out = np.c_[c * x - s * y + cx, s * x + c * y + cy]
    out[-1] = p1
    return out.tolist()


def path_to_polylines(d, tolerance=0.5):
    """SVG path data -> list of polylines (lists of [x, y]); closed sub-paths repeat the first point."""
    toks = [(m.group(1), m.group(2)) for m in _TOK.finditer(d)]
    if len(toks) > 400_000:
        raise ValueError("path too long")
    i, out, cur_line = 0, [], []
    cur, start = np.zeros(2), np.zeros(2)
    cmd, prev_ctrl, prev_cmd = None, None, ""

    def nums(k):
        nonlocal i
        vals = []
        for _ in range(k):
            if i >= len(toks) or toks[i][1] is None:
                raise ValueError("bad path data")
            vals.append(float(toks[i][1]))
            i += 1
        return vals

    while i < len(toks):
        if toks[i][0]:
            cmd = toks[i][0]
            i += 1
            if cmd in "Zz":
                if cur_line:
                    cur_line.append(start.tolist())
                    out.append(cur_line)
                    cur_line = []
                cur = start.copy()
                prev_cmd = "Z"
                continue
        elif cmd is None:
            raise ValueError("path must start with a command")
        elif cmd in "Zz":
            raise ValueError("numbers after closepath")
        rel = cmd.islower()
        C = cmd.upper()
        base = cur if rel else np.zeros(2)
        if C == "M":
            x, y = nums(2)
            if len(cur_line) > 1:
                out.append(cur_line)
            cur = base + (x, y)
            start = cur.copy()
            cur_line = [cur.tolist()]
            cmd = "l" if rel else "L"                       # further pairs are implicit lineto
            prev_cmd = "M"
            continue
        if not cur_line:
            cur_line = [cur.tolist()]
        if C == "L":
            cur = base + nums(2)
            cur_line.append(cur.tolist())
        elif C == "H":
            cur = np.array([(cur[0] if rel else 0) + nums(1)[0], cur[1]])
            cur_line.append(cur.tolist())
        elif C == "V":
            cur = np.array([cur[0], (cur[1] if rel else 0) + nums(1)[0]])
            cur_line.append(cur.tolist())
        elif C in "CS":
            if C == "C":
                v = nums(6)
                c1, c2, e = base + v[0:2], base + v[2:4], base + v[4:6]
            else:
                v = nums(4)
                c1 = 2 * cur - prev_ctrl if prev_cmd in "CS" and prev_ctrl is not None else cur
                c2, e = base + v[0:2], base + v[2:4]
            cur_line += _cubic(cur, c1, c2, e, tolerance)
            prev_ctrl, cur = c2, e
        elif C in "QT":
            if C == "Q":
                v = nums(4)
                q, e = base + v[0:2], base + v[2:4]
            else:
                v = nums(2)
                q = 2 * cur - prev_ctrl if prev_cmd in "QT" and prev_ctrl is not None else cur
                e = base + v[0:2]
            cur_line += _cubic(cur, cur + 2 / 3 * (q - cur), e + 2 / 3 * (q - e), e, tolerance)
            prev_ctrl, cur = q, e
        elif C == "A":
            v = nums(7)
            e = base + v[5:7]
            cur_line += _arc(cur, v[0], v[1], v[2], bool(v[3]), bool(v[4]), e, tolerance)
            cur = e
        else:
            raise ValueError("unknown path command")
        prev_cmd = C
    if len(cur_line) > 1:
        out.append(cur_line)
    return out


def _transform(value):
    m = np.eye(3)
    for name, args in re.findall(r"(matrix|translate|scale|rotate|skewX|skewY)\s*\(([^)]*)\)", value or ""):
        a = [float(x) for x in _NUM.findall(args)]
        t = np.eye(3)
        if name == "matrix" and len(a) == 6:
            t = np.array([[a[0], a[2], a[4]], [a[1], a[3], a[5]], [0, 0, 1]])
        elif name == "translate" and a:
            t[0, 2], t[1, 2] = a[0], a[1] if len(a) > 1 else 0.0
        elif name == "scale" and a:
            t[0, 0], t[1, 1] = a[0], a[1] if len(a) > 1 else a[0]
        elif name == "rotate" and a:
            r = math.radians(a[0])
            t = np.array([[math.cos(r), -math.sin(r), 0], [math.sin(r), math.cos(r), 0], [0, 0, 1]])
            if len(a) == 3:
                pre, post = np.eye(3), np.eye(3)
                pre[0, 2], pre[1, 2], post[0, 2], post[1, 2] = a[1], a[2], -a[1], -a[2]
                t = pre @ t @ post
        elif name == "skewX" and a:
            t[0, 1] = math.tan(math.radians(a[0]))
        elif name == "skewY" and a:
            t[1, 0] = math.tan(math.radians(a[0]))
        m = m @ t
    return m


def _style(el, inherited):
    st = dict(inherited)
    for k in ("stroke", "fill", "stroke-width", "opacity"):
        if el.get(k) is not None:
            st[k] = el.get(k)
    for part in (el.get("style") or "").split(";"):
        if ":" in part:
            k, v = part.split(":", 1)
            if k.strip() in ("stroke", "fill", "stroke-width", "opacity"):
                st[k.strip()] = v.strip()
    return st


def _f(el, name, default=0.0):
    m = _NUM.search(el.get(name) or "")
    return float(m.group()) if m else default


def read_svg(text, tolerance=0.5, max_paths=5000):
    """SVG text -> dict(width, height, paths). Each path: dict(points, closed, stroke, fill, width).
    Coordinates are in the SVG's user units after all transforms (viewBox origin removed)."""
    if isinstance(text, bytes):
        text = text.decode("utf-8")
    if len(text) > MAX_SVG:
        raise ValueError("SVG larger than 4 MB")
    if "<!DOCTYPE" in text or "<!ENTITY" in text:
        raise ValueError("SVG with a DTD or entities is refused")
    try:
        root = ET.fromstring(text)
    except ET.ParseError as exc:
        raise ValueError("not well-formed SVG") from exc
    tag = lambda el: el.tag.rsplit("}", 1)[-1]
    if tag(root) != "svg":
        raise ValueError("root element is not <svg>")
    vb = [float(x) for x in _NUM.findall(root.get("viewBox") or "")]
    width, height = _f(root, "width", vb[2] if len(vb) == 4 else 300.0), _f(root, "height", vb[3] if len(vb) == 4 else 150.0)
    base = np.eye(3)
    if len(vb) == 4 and vb[2] > 0 and vb[3] > 0:
        base = np.array([[width / vb[2], 0, -vb[0] * width / vb[2]], [0, height / vb[3], -vb[1] * height / vb[3]], [0, 0, 1]])
    paths = []

    def emit(lines, m, st, force_closed=False):
        for line in lines:
            if len(line) < 2:
                continue
            p = np.c_[np.asarray(line, np.float64), np.ones(len(line))] @ m.T
            scale = math.sqrt(abs(np.linalg.det(m[:2, :2])))
            wm = _NUM.search(st.get("stroke-width", "1") or "1")
            if len(paths) >= max_paths:
                raise ValueError("too many paths")
            closed = force_closed or (len(line) > 2 and np.allclose(line[0], line[-1]))
            paths.append(dict(points=p[:, :2].round(3).tolist(), closed=bool(closed),
                              stroke=parse_color(st.get("stroke")), fill=parse_color(st.get("fill", "black")),
                              width=round((float(wm.group()) if wm else 1.0) * scale, 3)))

    def walk(el, m, st, depth):
        if depth > 64:
            raise ValueError("SVG nesting too deep")
        t = tag(el)
        if t in ("defs", "clipPath", "mask", "symbol", "pattern", "style", "script", "metadata", "title", "desc"):
            return
        m = m @ _transform(el.get("transform"))
        st = _style(el, st)
        if t == "path":
            emit(path_to_polylines(el.get("d") or "", tolerance), m, st)
        elif t == "line":
            emit([[[_f(el, "x1"), _f(el, "y1")], [_f(el, "x2"), _f(el, "y2")]]], m, st)
        elif t in ("polyline", "polygon"):
            n = [float(x) for x in _NUM.findall(el.get("points") or "")]
            pts = [[n[i], n[i + 1]] for i in range(0, len(n) - 1, 2)]
            if t == "polygon" and pts:
                pts.append(pts[0])
            emit([pts], m, st)
        elif t == "rect":
            x, y, w, h = _f(el, "x"), _f(el, "y"), _f(el, "width"), _f(el, "height")
            if w > 0 and h > 0:
                emit([[[x, y], [x + w, y], [x + w, y + h], [x, y + h], [x, y]]], m, st)
        elif t in ("circle", "ellipse"):
            rx = _f(el, "r") if t == "circle" else _f(el, "rx")
            ry = rx if t == "circle" else _f(el, "ry")
            if rx > 0 and ry > 0:
                a = np.linspace(0, 2 * math.pi, 73)
                emit([np.c_[_f(el, "cx") + rx * np.cos(a), _f(el, "cy") + ry * np.sin(a)].tolist()], m, st, True)
        for child in el:
            walk(child, m, st, depth + 1)

    walk(root, base, {}, 0)
    return dict(width=width, height=height, paths=paths)


def outline(points, widths):
    """Closed outline polygon of a variable-width stroke (round-ish caps). `widths` per point."""
    p = np.asarray(points, np.float64)
    w = np.broadcast_to(np.asarray(widths, np.float64), (len(p),))
    if len(p) < 2:
        raise ValueError("outline needs at least two points")
    d = np.gradient(p, axis=0)
    n = np.linalg.norm(d, axis=1, keepdims=True)
    d = d / np.maximum(n, 1e-9)
    nrm = np.c_[-d[:, 1], d[:, 0]] * (w[:, None] / 2)
    cap0 = p[0] - d[0] * w[0] / 2
    cap1 = p[-1] + d[-1] * w[-1] / 2
    return np.r_[[cap0], p + nrm, [cap1], (p - nrm)[::-1]]


def write_svg(strokes, width, height, background=None):
    """strokes: list of dict(points, color=(r,g,b), width | widths, opacity=1). Returns SVG text.
    A stroke with `widths` (one per point) becomes a filled outline; with a single `width`, a
    round-capped stroked path."""
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %g %g" width="%g" height="%g">' % (width, height, width, height)]
    if background is not None:
        out.append('<rect width="100%%" height="100%%" fill="rgb(%d,%d,%d)"/>' % tuple(background))
    for s in strokes:
        col = "rgb(%d,%d,%d)" % tuple(int(v) for v in s.get("color", (0, 0, 0)))
        op = float(s.get("opacity", 1.0))
        op_attr = "" if op >= 0.999 else ' opacity="%.3f"' % op
        if "widths" in s:
            poly = outline(s["points"], s["widths"])
            dd = "M" + " L".join("%.2f %.2f" % (x, y) for x, y in poly) + " Z"
            out.append('<path d="%s" fill="%s"%s/>' % (dd, col, op_attr))
        else:
            dd = "M" + " L".join("%.2f %.2f" % (x, y) for x, y in s["points"])
            out.append('<path d="%s" fill="none" stroke="%s" stroke-width="%.2f" stroke-linecap="round" '
                       'stroke-linejoin="round"%s/>' % (dd, col, float(s.get("width", 2.0)), op_attr))
    out.append("</svg>")
    return "\n".join(out)
