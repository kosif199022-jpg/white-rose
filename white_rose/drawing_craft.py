"""حرفة الرسم: تشريح ومنظور ولون وخط يد وسبورة وشخصية ولوحة.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة نماذج
القلم الحي عند نقطة التثبيت HEAD 3a9a48c (``anatomy`` و
``perspective`` و``colour`` و``handwriting_strokes`` و
``whiteboard_doodle`` و``character_build`` و``painting`` و
``palette_lab``؛ و``gesture`` و``squash_stretch`` مغطّاتان
أصلًا في ``motion.craft`` فلا تُكرَّران هنا، كما لا يُكرَّر
``whiteboard_paint`` ولا ``look.grade``).

التنفيذ من الصفر بمكتبة Python القياسية فقط: هندسة نسب
ومنظور بنقاط محسوبة، مخططات لون بقيم RGB/hex، ضربات خط يد
بمسارات وعرض متغيّر بالضغط (من مسارات معطاة أو من هيكل
عظمي لصورة نقطية بتخفيف Zhang–Suen)، عمليات سبورة JSON
بأشكال وإحداثيات، بناء شخصية بسبع خطوات وفحص، ومختبر
لوحة (استخراج بقطع الوسيط، تناغم، تباين WCAG، ودراسة
قيم كرة مضيئة من حرفة التلوين). لا استيراد من القلم، لا
نسخ حرفي، لا copyleft، لا شبكة، لا خطوط خارجية: استخراج
الضربات من خطّ مرسوم (font) خارج النطاق هنا لأنّه يحتاج
تشكيلًا وتنقيطًا بغير القياسية، والمدخل مسارات أو bitmap.
"""

import colorsys
import math
from collections import deque

# ------------------------------------------------------------ أدوات عامة


def _r(value, digits=4):
    return round(float(value), digits)


def _num(value, name):
    try:
        out = float(value)
    except (TypeError, ValueError):
        raise ValueError("drawing_craft: %s must be numeric" % name)
    if not math.isfinite(out):
        raise ValueError("drawing_craft: %s must be finite" % name)
    return out


def _pos(value, name):
    out = _num(value, name)
    if out <= 0:
        raise ValueError("drawing_craft: %s must be positive" % name)
    return out


def _point(value, name):
    if not isinstance(value, (list, tuple)) or len(value) < 2:
        raise ValueError("drawing_craft: %s must be [x, y]" % name)
    return [_r(_num(value[0], name + ".x")), _r(_num(value[1], name + ".y"))]


def _dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def _lerp(a, b, frac):
    return [_r(a[0] + (b[0] - a[0]) * frac),
            _r(a[1] + (b[1] - a[1]) * frac)]


def _polyline_length(points):
    return sum(_dist(points[i], points[i + 1])
               for i in range(len(points) - 1))


def _partial_polyline(points, frac):
    """أول ``frac`` من طول المسار، بنقطة قطع مستوفاة."""
    if frac <= 0 or not points:
        return []
    if frac >= 1:
        return [list(p) for p in points]
    target = _polyline_length(points) * frac
    out = [list(points[0])]
    walked = 0.0
    for i in range(len(points) - 1):
        seg = _dist(points[i], points[i + 1])
        if walked + seg >= target:
            rest = 0.0 if seg == 0 else (target - walked) / seg
            out.append(_lerp(points[i], points[i + 1], rest))
            return out
        walked += seg
        out.append(list(points[i + 1]))
    return out


def _bbox(points):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    return [_r(min(xs)), _r(min(ys)), _r(max(xs)), _r(max(ys))]


def _finding(code, severity, message):
    return {"code": code, "severity": severity, "message": message}


def _verdict(findings):
    errors = sum(1 for f in findings if f["severity"] == "error")
    return {"ok": errors == 0, "errors": errors,
            "warnings": len(findings) - errors, "findings": findings}


def _hex_to_rgb(value, name="colour"):
    if not isinstance(value, str):
        raise ValueError("drawing_craft: %s must be '#rrggbb'" % name)
    text = value.strip().lstrip("#")
    if len(text) == 3:
        text = "".join(c * 2 for c in text)
    if len(text) != 6:
        raise ValueError("drawing_craft: %s must be '#rrggbb'" % name)
    try:
        return [int(text[i:i + 2], 16) for i in (0, 2, 4)]
    except ValueError:
        raise ValueError("drawing_craft: %s must be '#rrggbb'" % name)


def _rgb_to_hex(rgb):
    return "#%02x%02x%02x" % tuple(
        max(0, min(255, int(round(c)))) for c in rgb)


def _rgb_value(value, name="colour"):
    if isinstance(value, str):
        return _hex_to_rgb(value, name)
    if isinstance(value, (list, tuple)) and len(value) == 3:
        rgb = [_num(c, name) for c in value]
        if any(c < 0 or c > 255 for c in rgb):
            raise ValueError("drawing_craft: %s channels in 0..255" % name)
        return [int(round(c)) for c in rgb]
    raise ValueError("drawing_craft: %s must be hex or [r, g, b]" % name)


def _hue_rgb(hue, saturation, value):
    r, g, b = colorsys.hsv_to_rgb((hue % 360.0) / 360.0,
                                  saturation, value)
    return [int(round(c * 255)) for c in (r, g, b)]


def _colour_row(role, hue, saturation, value, share=None):
    rgb = _hue_rgb(hue, saturation, value)
    row = {"role": role, "hue": _r(hue % 360.0, 2), "rgb": rgb,
           "hex": _rgb_to_hex(rgb)}
    if share is not None:
        row["area_share"] = _r(share)
    return row


# ------------------------------------------------------- 1) التشريح والنسب

FIGURE_STATIONS = ("chin", "nipples", "navel", "crotch", "mid_thigh",
                   "knees", "calves", "feet")


def anatomy_plan(head_height=300.0, head_width=None, body_height=None,
                 origin=(0.0, 0.0), face=None):
    """نسب رأس بثلاثيات وعرض خمس عيون، وجسم بثمانية رؤوس.

    ``origin`` أعلى-يسار صندوق الرأس. ``face`` اختياري
    ``{eye_left, eye_right, lip_base}`` لفحص مثلث الوجه
    متساوي الأضلاع (زاويتا العينين الخارجيتان وقاعدة الشفة).
    """
    h = _pos(head_height, "head_height")
    w = _pos(head_width, "head_width") if head_width is not None \
        else _r(h * 0.75)
    ox, oy = _point(origin, "origin")
    cx = ox + w / 2.0
    eye = w / 5.0
    landmarks = {
        "hairline_y": _r(oy), "brow_y": _r(oy + h / 3.0),
        "eye_line_y": _r(oy + h / 2.0),
        "nose_base_y": _r(oy + 2.0 * h / 3.0), "chin_y": _r(oy + h),
        "ear_top_y": _r(oy + h / 2.0),
        "ear_bottom_y": _r(oy + 2.0 * h / 3.0),
        "mouth_y": _r(oy + h / 2.0 + 2.0 * eye),
        "centre_x": _r(cx), "eye_width": _r(eye),
        "left_eye": {"x0": _r(ox + eye), "x1": _r(ox + 2 * eye),
                     "centre": [_r(ox + 1.5 * eye), _r(oy + h / 2.0)]},
        "right_eye": {"x0": _r(ox + 3 * eye), "x1": _r(ox + 4 * eye),
                      "centre": [_r(ox + 3.5 * eye), _r(oy + h / 2.0)]},
        "nose": {"x0": _r(cx - eye / 2.0), "x1": _r(cx + eye / 2.0),
                 "tip": [_r(cx), _r(oy + h / 2.0 + 1.5 * eye)]},
        "mouth_width": _r(1.5 * eye),
    }
    construction = {
        "cranium_ellipse": {"centre": [_r(cx), _r(oy + h / 3.0)],
                            "rx": _r(w / 2.0), "ry": _r(h / 3.0)},
        "jaw_polygon": [[_r(ox + 0.08 * w), _r(oy + 2.0 * h / 3.0)],
                        [_r(ox + 0.92 * w), _r(oy + 2.0 * h / 3.0)],
                        [_r(cx + 0.18 * w), _r(oy + h)],
                        [_r(cx - 0.18 * w), _r(oy + h)]],
        "thirds_y": [_r(oy), _r(oy + h / 3.0), _r(oy + 2.0 * h / 3.0),
                     _r(oy + h)],
    }
    figure = None
    if body_height is not None:
        total = _pos(body_height, "body_height")
        unit = total / 8.0
        figure = {"body_height": _r(total), "head_unit": _r(unit),
                  "stations": {name: _r(unit * (i + 1))
                               for i, name in enumerate(FIGURE_STATIONS)}}
    triangle = None
    if face is not None:
        if not isinstance(face, dict):
            raise ValueError("drawing_craft: face must be a dict")
        left = _point(face.get("eye_left"), "face.eye_left")
        right = _point(face.get("eye_right"), "face.eye_right")
        lip = _point(face.get("lip_base"), "face.lip_base")
        sides = [_dist(left, right), _dist(left, lip), _dist(right, lip)]
        mean = sum(sides) / 3.0
        worst = max(abs(s - mean) for s in sides)
        triangle = {"sides": [_r(s) for s in sides], "mean": _r(mean),
                    "relative_deviation":
                        _r(worst / mean) if mean else 0.0}
    return {"capability": "visual.anatomy", "head_height": _r(h),
            "head_width": _r(w), "origin": [ox, oy],
            "landmarks": landmarks, "construction": construction,
            "figure": figure, "face_triangle": triangle}


def anatomy_check(plan):
    findings = []
    lm = plan["landmarks"]
    thirds = plan["construction"]["thirds_y"]
    gaps = [thirds[i + 1] - thirds[i] for i in range(3)]
    if max(gaps) - min(gaps) > 0.01 * plan["head_height"]:
        findings.append(_finding("thirds-uneven", "error",
                                 "ثلاثيات الرأس غير متساوية"))
    if abs(lm["eye_line_y"] - (thirds[0] + thirds[3]) / 2.0) > 0.01:
        findings.append(_finding("eye-line-off-centre", "error",
                                 "خط العين ليس في منتصف الرأس"))
    if lm["mouth_y"] >= lm["chin_y"]:
        findings.append(_finding("mouth-below-chin", "warning",
                                 "الفم عند الذقن أو أسفله — الرأس أعرض "
                                 "من اللازم نسبة لطوله"))
    tri = plan.get("face_triangle")
    if tri and tri["relative_deviation"] > 0.05:
        findings.append(_finding(
            "face-triangle", "warning",
            "مثلث الوجه ينحرف %.1f%% عن تساوي الأضلاع"
            % (tri["relative_deviation"] * 100)))
    fig = plan.get("figure")
    if fig and abs(fig["head_unit"] - plan["head_height"]) \
            > 0.05 * plan["head_height"]:
        findings.append(_finding(
            "head-unit-mismatch", "warning",
            "وحدة الرأس في الجسم %.1f لا تطابق طول الرأس %.1f"
            % (fig["head_unit"], plan["head_height"])))
    return _verdict(findings)


def anatomy_report(plan):
    check = anatomy_check(plan)
    lm = plan["landmarks"]
    lines = ["التشريح: رأس %.0f×%.0f، عين %.1f، خط العين y=%.1f، "
             "الأنف y=%.1f، الذقن y=%.1f — %s"
             % (plan["head_height"], plan["head_width"], lm["eye_width"],
                lm["eye_line_y"], lm["nose_base_y"], lm["chin_y"],
                "يُسلَّم" if check["ok"] else "ممنوع التسليم")]
    lines += ["[%s] %s" % (f["severity"], f["message"])
              for f in check["findings"]]
    return dict(plan, **check, text="\n".join(lines))


# ------------------------------------------------------------ 2) المنظور


def _line_distance(point, a, b):
    """بعد نقطة عن المستقيم المارّ بـ a و b."""
    length = _dist(a, b)
    if length == 0:
        raise ValueError("drawing_craft: degenerate line")
    return abs((b[1] - a[1]) * point[0] - (b[0] - a[0]) * point[1]
               + b[0] * a[1] - b[1] * a[0]) / length


def perspective_plan(width=960.0, height=540.0, horizon_y=None,
                     vp_left=None, vp_right=None, box=None,
                     grid_targets=None, edges=None):
    """منظور بنقطتي تلاشٍ: أفق وصندوق وأشعة شبكة وحواف مفحوصة.

    ``box``: ``{front_x, top_y, bottom_y, left_frac, right_frac}``
    — الحافة الأمامية عمودية، والعمق كسر من الطريق نحو نقطة
    التلاشي. ``edges`` حواف إضافية ``{from, to, vp}`` حيث vp
    ‏"left"/"right"/نقطة، تُفحص تقاربها عدديًا.
    """
    w = _pos(width, "width")
    h = _pos(height, "height")
    horizon = _num(horizon_y, "horizon_y") if horizon_y is not None \
        else _r(h * 0.45)
    left = _point(vp_left, "vp_left") if vp_left is not None \
        else [_r(-0.2 * w), horizon]
    right = _point(vp_right, "vp_right") if vp_right is not None \
        else [_r(1.2 * w), horizon]
    spec = {"front_x": 0.5 * w, "top_y": 0.35 * h, "bottom_y": 0.85 * h,
            "left_frac": 0.45, "right_frac": 0.45}
    if box is not None:
        if not isinstance(box, dict):
            raise ValueError("drawing_craft: box must be a dict")
        spec.update(box)
    front_x = _num(spec["front_x"], "box.front_x")
    top_y = _num(spec["top_y"], "box.top_y")
    bottom_y = _num(spec["bottom_y"], "box.bottom_y")
    if bottom_y <= top_y:
        raise ValueError("drawing_craft: box.bottom_y must exceed top_y")
    fracs = {}
    for key in ("left_frac", "right_frac"):
        frac = _num(spec[key], "box." + key)
        if not 0 < frac < 1:
            raise ValueError("drawing_craft: box.%s in (0, 1)" % key)
        fracs[key] = frac
    front_top = [_r(front_x), _r(top_y)]
    front_bottom = [_r(front_x), _r(bottom_y)]
    corners = {
        "front_top": front_top, "front_bottom": front_bottom,
        "left_top": _lerp(front_top, left, fracs["left_frac"]),
        "left_bottom": _lerp(front_bottom, left, fracs["left_frac"]),
        "right_top": _lerp(front_top, right, fracs["right_frac"]),
        "right_bottom": _lerp(front_bottom, right, fracs["right_frac"]),
    }
    box_edges = []
    for name, a, b, vp in (
            ("top-left", "front_top", "left_top", "left"),
            ("bottom-left", "front_bottom", "left_bottom", "left"),
            ("top-right", "front_top", "right_top", "right"),
            ("bottom-right", "front_bottom", "right_bottom", "right")):
        box_edges.append({"name": name, "from": corners[a],
                          "to": corners[b], "vp": vp})
    faces = {
        "left": [corners["front_top"], corners["left_top"],
                 corners["left_bottom"], corners["front_bottom"]],
        "right": [corners["front_top"], corners["right_top"],
                  corners["right_bottom"], corners["front_bottom"]],
        "roof": [corners["left_top"], corners["front_top"],
                 corners["right_top"]],
    }
    targets = grid_targets if grid_targets is not None else [
        corners["front_top"], corners["front_bottom"],
        [0.0, h], [w, h], [0.0, 0.0], [w, 0.0]]
    rays = []
    for side, vp in (("left", left), ("right", right)):
        for i, target in enumerate(targets):
            rays.append({"vp": side, "from": vp,
                         "to": _point(target, "grid_targets[%d]" % i)})
    extra = []
    for i, edge in enumerate(edges or []):
        if not isinstance(edge, dict):
            raise ValueError("drawing_craft: edges[%d] must be a dict" % i)
        vp = edge.get("vp", "left")
        if vp not in ("left", "right"):
            vp = _point(vp, "edges[%d].vp" % i)
        extra.append({"name": str(edge.get("name", "edge-%d" % i)),
                      "from": _point(edge.get("from"), "edge.from"),
                      "to": _point(edge.get("to"), "edge.to"), "vp": vp})
    return {"capability": "visual.perspective", "width": _r(w),
            "height": _r(h), "horizon_y": horizon,
            "vp_left": left, "vp_right": right,
            "horizon_line": [[0.0, horizon], [_r(w), horizon]],
            "box_corners": corners, "box_edges": box_edges,
            "faces": faces, "grid_rays": rays, "edges": extra}


def perspective_check(plan, tol=1.0):
    findings = []
    for side in ("vp_left", "vp_right"):
        if abs(plan[side][1] - plan["horizon_y"]) > tol:
            findings.append(_finding(
                "vp-off-horizon", "error",
                "%s خارج خط الأفق بـ%.1f" % (side,
                                              abs(plan[side][1]
                                                  - plan["horizon_y"]))))
    vps = {"left": plan["vp_left"], "right": plan["vp_right"]}
    for edge in plan["box_edges"] + plan["edges"]:
        vp = vps[edge["vp"]] if isinstance(edge["vp"], str) else edge["vp"]
        miss = _line_distance(vp, edge["from"], edge["to"])
        edge["vp_miss"] = _r(miss)
        if miss > tol:
            findings.append(_finding(
                "edge-misses-vp", "error",
                "الحافة %r تخطئ نقطة تلاشيها بـ%.2f" % (edge["name"], miss)))
    for name, corner in plan["box_corners"].items():
        if not (0 <= corner[0] <= plan["width"]
                and 0 <= corner[1] <= plan["height"]):
            findings.append(_finding(
                "corner-outside", "warning",
                "الركن %s خارج اللوحة %s" % (name, corner)))
    return _verdict(findings)


def perspective_report(plan):
    check = perspective_check(plan)
    lines = ["المنظور: أفق y=%.1f، تلاشٍ يسار %s يمين %s، %d شعاع شبكة "
             "— %s" % (plan["horizon_y"], plan["vp_left"], plan["vp_right"],
                       len(plan["grid_rays"]),
                       "يُسلَّم" if check["ok"] else "ممنوع التسليم")]
    lines += ["[%s] %s" % (f["severity"], f["message"])
              for f in check["findings"]]
    return dict(plan, **check, text="\n".join(lines))


# ------------------------------------------------------- 3) مخططات اللون

SCHEME_OFFSETS = {
    "complementary": [("base", 0), ("complement", 180)],
    "analogous": [("base", 0), ("neighbour-a", 30), ("neighbour-b", -30)],
    "triadic": [("base", 0), ("triad-a", 120), ("triad-b", 240)],
    "split_complementary": [("base", 0), ("split-a", 150),
                            ("split-b", 210)],
    "tetradic": [("base", 0), ("tetrad-a", 60), ("complement", 180),
                  ("tetrad-b", 240)],
    "monochromatic": [("base", 0), ("shade", 0), ("tint", 0)],
}
_AREA_WEIGHTS = (0.60, 0.30, 0.10, 0.06, 0.04)


def _area_shares(count):
    weights = list(_AREA_WEIGHTS[:count])
    while len(weights) < count:
        weights.append(weights[-1] / 2.0)
    total = sum(weights)
    return [wgt / total for wgt in weights]


def colour_scheme_plan(base_hue=None, base=None, scheme="dual",
                       hue_b=None, saturation=0.72, value=0.86,
                       width=None, height=None, shapes=None):
    """مخطط لون: ثنائي (قاعدتان ومكمّلتاهما) أو تناغم معروف.

    يعيد ألوانًا بـ hue/RGB/hex وحصص مساحة كبيرة/متوسطة/
    صغيرة، وتقاطعات أثلاث الإطار إن أُعطي مقاسه، ومسار عين
    من أكبر شكل لأصغره إن أُعطيت ``shapes``.
    """
    if base is not None:
        rgb = _rgb_value(base, "base")
        hue = colorsys.rgb_to_hsv(*(c / 255.0 for c in rgb))[0] * 360.0
    elif base_hue is not None:
        hue = _num(base_hue, "base_hue") % 360.0
    else:
        raise ValueError("drawing_craft: colour scheme needs base_hue "
                         "or base")
    sat = _num(saturation, "saturation")
    val = _num(value, "value")
    if not 0 <= sat <= 1 or not 0 <= val <= 1:
        raise ValueError("drawing_craft: saturation/value in [0, 1]")
    if scheme == "dual":
        second = _num(hue_b, "hue_b") % 360.0 if hue_b is not None \
            else (hue + 150.0) % 360.0
        spec = [("base-a", hue, sat, val),
                ("complement-a", hue + 180.0, sat, val),
                ("base-b", second, sat, val),
                ("complement-b", second + 180.0, sat, val)]
    elif scheme in SCHEME_OFFSETS:
        spec = []
        for role, offset in SCHEME_OFFSETS[scheme]:
            s, v = sat, val
            if role == "shade":
                v = val * 0.55
            elif role == "tint":
                s, v = sat * 0.45, min(1.0, val * 1.12)
            spec.append((role, hue + offset, s, v))
    else:
        raise ValueError("drawing_craft: unknown scheme %r (want dual "
                         "or %s)" % (scheme, sorted(SCHEME_OFFSETS)))
    shares = _area_shares(len(spec))
    colours = [_colour_row(role, h, s, v, share)
               for (role, h, s, v), share in zip(spec, shares)]
    thirds = None
    if width is not None and height is not None:
        w = _pos(width, "width")
        hgt = _pos(height, "height")
        thirds = {"vertical_x": [_r(w / 3.0), _r(2 * w / 3.0)],
                  "horizontal_y": [_r(hgt / 3.0), _r(2 * hgt / 3.0)],
                  "intersections": [[_r(x), _r(y)]
                                    for x in (w / 3.0, 2 * w / 3.0)
                                    for y in (hgt / 3.0, 2 * hgt / 3.0)]}
    eye_path = None
    if shapes is not None:
        rows = []
        for i, shape in enumerate(shapes):
            if not isinstance(shape, dict):
                raise ValueError("drawing_craft: shapes[%d] dict" % i)
            rows.append({"name": str(shape.get("name", "shape-%d" % i)),
                         "at": _point(shape.get("at"), "shape.at"),
                         "area": _pos(shape.get("area"), "shape.area")})
        rows.sort(key=lambda row: -row["area"])
        eye_path = rows
    return {"capability": "look.colour_scheme", "scheme": scheme,
            "base_hue": _r(hue, 2), "colours": colours,
            "thirds": thirds, "eye_path": eye_path}


def colour_scheme_check(plan):
    findings = []
    colours = plan["colours"]
    total = sum(c["area_share"] for c in colours)
    if abs(total - 1.0) > 0.01:
        findings.append(_finding("area-shares", "error",
                                 "حصص المساحة لا تجمع إلى 1"))
    by_role = {c["role"]: c["hue"] for c in colours}
    for base_role, comp_role in (("base", "complement"),
                                 ("base-a", "complement-a"),
                                 ("base-b", "complement-b")):
        if base_role in by_role and comp_role in by_role:
            diff = abs((by_role[comp_role] - by_role[base_role]) % 360.0
                       - 180.0)
            if diff > 0.5:
                findings.append(_finding(
                    "complement-off", "error",
                    "المكمّلة %s ليست على 180° من قاعدتها" % comp_role))
    hues = [c["hue"] for c in colours]
    for i in range(len(hues)):
        for j in range(i + 1, len(hues)):
            gap = abs(hues[i] - hues[j]) % 360.0
            gap = min(gap, 360.0 - gap)
            if 0 < gap < 10 and plan["scheme"] != "analogous":
                findings.append(_finding(
                    "hues-too-close", "warning",
                    "درجتا لون على بعد %.1f° فقط" % gap))
    return _verdict(findings)


def colour_scheme_report(plan):
    check = colour_scheme_check(plan)
    lines = ["مخطط اللون %s من %.0f°: %s — %s"
             % (plan["scheme"], plan["base_hue"],
                "، ".join("%s %s" % (c["role"], c["hex"])
                          for c in plan["colours"]),
                "يُسلَّم" if check["ok"] else "ممنوع التسليم")]
    lines += ["[%s] %s" % (f["severity"], f["message"])
              for f in check["findings"]]
    return dict(plan, **check, text="\n".join(lines))


# ---------------------------------------------------------- 4) خط اليد


def _thin_bitmap(grid):
    """تخفيف Zhang–Suen لشبكة 0/1 حتى هيكل بعرض بكسل."""
    grid = [row[:] for row in grid]
    height, width = len(grid), len(grid[0])

    def neighbours(x, y):
        return [grid[y - 1][x], grid[y - 1][x + 1], grid[y][x + 1],
                grid[y + 1][x + 1], grid[y + 1][x], grid[y + 1][x - 1],
                grid[y][x - 1], grid[y - 1][x - 1]]

    changed = True
    while changed:
        changed = False
        for step in (0, 1):
            doomed = []
            for y in range(1, height - 1):
                for x in range(1, width - 1):
                    if not grid[y][x]:
                        continue
                    p = neighbours(x, y)
                    count = sum(p)
                    if not 2 <= count <= 6:
                        continue
                    transitions = sum(1 for i in range(8)
                                      if p[i] == 0 and p[(i + 1) % 8] == 1)
                    if transitions != 1:
                        continue
                    if step == 0:
                        if p[0] * p[2] * p[4] or p[2] * p[4] * p[6]:
                            continue
                    elif p[0] * p[2] * p[6] or p[0] * p[4] * p[6]:
                        continue
                    doomed.append((x, y))
            if doomed:
                changed = True
                for x, y in doomed:
                    grid[y][x] = 0
    return grid


def _distance_to_background(grid):
    """مسافة كل بكسل حبر لأقرب خلفية (BFS متعدد المصادر)."""
    height, width = len(grid), len(grid[0])
    dist = [[-1] * width for _ in range(height)]
    queue = deque()
    for y in range(height):
        for x in range(width):
            if not grid[y][x]:
                dist[y][x] = 0
                queue.append((x, y))
    while queue:
        x, y = queue.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < width and 0 <= ny < height \
                    and dist[ny][nx] < 0:
                dist[ny][nx] = dist[y][x] + 1
                queue.append((nx, ny))
    return dist


def _trace_skeleton(skeleton, dist):
    """تتبّع بكسلات الهيكل مساراتٍ، والعرض من تحويل المسافة."""
    height, width = len(skeleton), len(skeleton[0])
    remaining = {(x, y) for y in range(height) for x in range(width)
                 if skeleton[y][x]}

    def neighbours(cell):
        x, y = cell
        return [(x + dx, y + dy) for dy in (-1, 0, 1)
                for dx in (-1, 0, 1) if (dx or dy)
                and (x + dx, y + dy) in remaining]

    strokes = []
    while remaining:
        endpoints = [c for c in remaining if len(neighbours(c)) <= 1]
        start = min(endpoints or remaining, key=lambda c: (c[1], c[0]))
        path = [start]
        remaining.discard(start)
        previous = None
        current = start
        while True:
            options = neighbours(current)
            if not options:
                break
            if previous is not None and len(options) > 1:
                heading = (current[0] - previous[0],
                           current[1] - previous[1])
                options.sort(key=lambda c: -(
                    (c[0] - current[0]) * heading[0]
                    + (c[1] - current[1]) * heading[1]))
            nxt = options[0]
            path.append(nxt)
            remaining.discard(nxt)
            previous, current = current, nxt
        strokes.append({
            "points": [[float(x), float(y)] for x, y in path],
            "widths": [_r(max(1.0, 2.0 * dist[y][x] - 1.0))
                       for x, y in path]})
    # النقاط والعلامات الصغيرة أخيرًا، كترتيب كتابة اليد.
    strokes.sort(key=lambda s: (len(s["points"]) <= 3,
                                s["points"][0][1], s["points"][0][0]))
    return strokes


def _resample(points, pressures, step):
    if len(points) < 2 or _polyline_length(points) < step:
        return points, pressures
    out_p, out_w = [points[0]], [pressures[0]]
    carry = step
    for i in range(len(points) - 1):
        a, b = points[i], points[i + 1]
        seg = _dist(a, b)
        walked = 0.0
        while seg and walked + carry <= seg:
            walked += carry
            frac = walked / seg
            out_p.append(_lerp(a, b, frac))
            out_w.append(pressures[i] + (pressures[i + 1]
                                          - pressures[i]) * frac)
            carry = step
        carry -= seg - walked
    if _dist(out_p[-1], points[-1]) > 1e-6:
        out_p.append(points[-1])
        out_w.append(pressures[-1])
    return out_p, out_w


def _smooth(points, pressures):
    """تنعيم Chaikin واحد يحفظ الطرفين."""
    if len(points) < 3:
        return points, pressures
    out_p, out_w = [points[0]], [pressures[0]]
    for i in range(len(points) - 1):
        for frac in (0.25, 0.75):
            out_p.append(_lerp(points[i], points[i + 1], frac))
            out_w.append(pressures[i] * (1 - frac)
                         + pressures[i + 1] * frac)
    out_p.append(points[-1])
    out_w.append(pressures[-1])
    return out_p, out_w


def _derive_pressure(points):
    """ضغط من سرعة القلم وانحنائه: البطيء المنحني أثقل حبرًا."""
    if len(points) < 2:
        return [0.8] * len(points)
    speeds = [_dist(points[i], points[i + 1])
              for i in range(len(points) - 1)]
    mean = sum(speeds) / len(speeds) or 1.0
    pressures = []
    for i, point in enumerate(points):
        speed = speeds[min(i, len(speeds) - 1)] / mean
        pressure = 1.05 - 0.45 * min(speed, 2.0) / 2.0
        if 0 < i < len(points) - 1:
            v1 = (point[0] - points[i - 1][0], point[1] - points[i - 1][1])
            v2 = (points[i + 1][0] - point[0],
                  points[i + 1][1] - point[1])
            turn = abs(v1[0] * v2[1] - v1[1] * v2[0]) / (
                (math.hypot(*v1) or 1.0) * (math.hypot(*v2) or 1.0))
            pressure += 0.25 * turn
        pressures.append(max(0.2, min(1.0, pressure)))
    return pressures


def handwriting_plan(strokes=None, bitmap=None, speed_px_s=260.0,
                     min_width=1.5, max_width=7.0, gap_s=0.06,
                     step_px=4.0, smooth=True):
    """ضربات خط يد: مسارات بعرض متغيّر بالضغط وخط زمني.

    المدخل إمّا ``strokes``: قائمة ``{points: [[x,y] أو
    [x,y,pressure]]}``، أو ``bitmap``: صفوف نصية ``#``/``.``
    تُخفَّف لهيكل وتُتتبَّع وعرضها من تحويل المسافة. الضغط
    غير المعطى يُشتق من سرعة القلم وانحنائه، والطرفان
    يُخفَّفان (taper). المدة من طول الضربة وسرعة الكتابة.
    """
    speed = _pos(speed_px_s, "speed_px_s")
    low = _pos(min_width, "min_width")
    high = _pos(max_width, "max_width")
    if high < low:
        raise ValueError("drawing_craft: max_width below min_width")
    gap = _num(gap_s, "gap_s")
    if gap < 0:
        raise ValueError("drawing_craft: gap_s must not be negative")
    step = _pos(step_px, "step_px")
    raw = []
    if bitmap is not None:
        if not isinstance(bitmap, list) or not bitmap \
                or not all(isinstance(row, str) for row in bitmap):
            raise ValueError("drawing_craft: bitmap must be text rows")
        width = max(len(row) for row in bitmap)
        grid = [[1 if x < len(row) and row[x] == "#" else 0
                 for x in range(width)] for row in bitmap]
        if not any(any(row) for row in grid):
            raise ValueError("drawing_craft: bitmap has no ink")
        padded = [[0] * (width + 2)] + [[0] + row + [0] for row in grid] \
            + [[0] * (width + 2)]
        skeleton = _thin_bitmap(padded)
        dist = _distance_to_background(padded)
        for stroke in _trace_skeleton(skeleton, dist):
            raw.append({"points": [[p[0] - 1, p[1] - 1]
                                   for p in stroke["points"]],
                        "widths": stroke["widths"]})
    elif strokes is not None:
        if not isinstance(strokes, list) or not strokes:
            raise ValueError("drawing_craft: strokes must be a list")
        for i, stroke in enumerate(strokes):
            if not isinstance(stroke, dict) \
                    or not isinstance(stroke.get("points"), list) \
                    or not stroke["points"]:
                raise ValueError("drawing_craft: strokes[%d].points" % i)
            points, pressures = [], []
            for raw_point in stroke["points"]:
                points.append(_point(raw_point, "stroke point"))
                if len(raw_point) > 2:
                    pressure = _num(raw_point[2], "pressure")
                    if not 0 <= pressure <= 1:
                        raise ValueError(
                            "drawing_craft: pressure in [0, 1]")
                    pressures.append(pressure)
            raw.append({"points": points,
                        "pressures": pressures
                        if len(pressures) == len(points) else None})
    else:
        raise ValueError("drawing_craft: handwriting needs strokes "
                         "or bitmap")
    out = []
    clock = 0.0
    for i, stroke in enumerate(raw):
        points = stroke["points"]
        if stroke.get("widths"):
            pressures = [max(0.0, min(1.0, (w - low) / (high - low)))
                         if high > low else 0.8
                         for w in stroke["widths"]]
        elif stroke.get("pressures"):
            pressures = stroke["pressures"]
        else:
            pressures = _derive_pressure(points)
        points, pressures = _resample(points, pressures, step)
        if smooth:
            points, pressures = _smooth(points, pressures)
        count = len(points)
        widths = []
        for j, pressure in enumerate(pressures):
            taper = 1.0
            if count > 2:
                edge = min(j, count - 1 - j) / max(1.0, 0.15 * count)
                taper = 0.35 + 0.65 * min(1.0, edge)
            widths.append(_r((low + (high - low) * pressure) * taper, 3))
        length = _polyline_length(points)
        duration = max(0.05, length / speed)
        out.append({"index": i, "points": points,
                    "pressures": [_r(p, 3) for p in pressures],
                    "widths": widths, "length_px": _r(length, 2),
                    "start_s": _r(clock, 4),
                    "end_s": _r(clock + duration, 4),
                    "duration_s": _r(duration, 4),
                    "bbox": _bbox(points)})
        clock += duration + gap
    return {"capability": "visual.handwriting", "strokes": out,
            "duration_s": _r(out[-1]["end_s"], 4) if out else 0.0,
            "speed_px_s": speed, "min_width": low, "max_width": high}


def handwriting_frame(plan, t):
    """المرئي من الضربات عند الزمن t (دالة خالصة في t)."""
    moment = _num(t, "t")
    visible = []
    for stroke in plan["strokes"]:
        if moment <= stroke["start_s"]:
            frac = 0.0
        elif moment >= stroke["end_s"]:
            frac = 1.0
        else:
            frac = (moment - stroke["start_s"]) / stroke["duration_s"]
        points = _partial_polyline(stroke["points"], frac)
        keep = max(0, len(points))
        visible.append({"index": stroke["index"], "progress": _r(frac),
                        "points": points,
                        "widths": stroke["widths"][:keep]})
    return {"t": _r(moment, 4), "strokes": visible}


def handwriting_check(plan):
    findings = []
    if not plan["strokes"]:
        findings.append(_finding("no-strokes", "error", "لا ضربات"))
    previous_end = -1.0
    for stroke in plan["strokes"]:
        if stroke["length_px"] <= 0 and len(stroke["points"]) > 1:
            findings.append(_finding(
                "zero-length", "warning",
                "الضربة %d بلا طول" % stroke["index"]))
        if stroke["start_s"] < previous_end - 1e-6:
            findings.append(_finding(
                "timeline-overlap", "error",
                "الضربة %d تبدأ قبل انتهاء سابقتها" % stroke["index"]))
        previous_end = stroke["end_s"]
        if any(w <= 0 or w > plan["max_width"] + 1e-6
               for w in stroke["widths"]):
            findings.append(_finding(
                "width-range", "error",
                "عرض الضربة %d خارج النطاق" % stroke["index"]))
    return _verdict(findings)


def handwriting_report(plan):
    check = handwriting_check(plan)
    lines = ["خط اليد: %d ضربة، %.2f ث، أطولها %.0f بكسل — %s"
             % (len(plan["strokes"]), plan["duration_s"],
                max((s["length_px"] for s in plan["strokes"]),
                    default=0.0),
                "يُسلَّم" if check["ok"] else "ممنوع التسليم")]
    lines += ["[%s] %s" % (f["severity"], f["message"])
              for f in check["findings"]]
    return dict(plan, **check, text="\n".join(lines))


# ----------------------------------------------------- 5) رسوم السبورة

DOODLE_KINDS = ("sun", "house", "tree", "arrow", "star", "check",
                "heart", "cloud", "flower")
_OPS = ("write", "line", "rect", "ellipse", "path", "doodle", "erase")


def _ellipse_points(cx, cy, rx, ry, count=40, start=0.0, sweep=2 * math.pi):
    return [[_r(cx + rx * math.cos(start + sweep * i / count)),
             _r(cy + ry * math.sin(start + sweep * i / count))]
            for i in range(count + 1)]


def _doodle_strokes(kind, x, y, w, h):
    """أشكال doodle كمسارات داخل صندوق (x, y, w, h)."""
    cx, cy = x + w / 2.0, y + h / 2.0
    if kind == "sun":
        strokes = [_ellipse_points(cx, cy, w * 0.28, h * 0.28)]
        for i in range(8):
            angle = i * math.pi / 4.0
            strokes.append([
                [_r(cx + w * 0.36 * math.cos(angle)),
                 _r(cy + h * 0.36 * math.sin(angle))],
                [_r(cx + w * 0.48 * math.cos(angle)),
                 _r(cy + h * 0.48 * math.sin(angle))]])
        return strokes
    if kind == "house":
        return [[[x + 0.15 * w, y + h], [x + 0.15 * w, y + 0.45 * h],
                 [x + 0.85 * w, y + 0.45 * h], [x + 0.85 * w, y + h],
                 [x + 0.15 * w, y + h]],
                [[x + 0.05 * w, y + 0.45 * h], [cx, y + 0.05 * h],
                 [x + 0.95 * w, y + 0.45 * h]],
                [[x + 0.42 * w, y + h], [x + 0.42 * w, y + 0.68 * h],
                 [x + 0.58 * w, y + 0.68 * h], [x + 0.58 * w, y + h]]]
    if kind == "tree":
        return [_ellipse_points(cx, y + 0.32 * h, w * 0.34, h * 0.30),
                [[cx, y + 0.58 * h], [cx, y + h]],
                [[cx, y + 0.78 * h], [x + 0.28 * w, y + 0.62 * h]],
                [[cx, y + 0.70 * h], [x + 0.72 * w, y + 0.55 * h]]]
    if kind == "arrow":
        return [[[x, cy], [x + w, cy]],
                [[x + 0.72 * w, y + 0.22 * h], [x + w, cy],
                 [x + 0.72 * w, y + 0.78 * h]]]
    if kind == "star":
        points = []
        for i in range(11):
            angle = -math.pi / 2.0 + i * math.pi / 5.0
            radius = 0.5 if i % 2 == 0 else 0.21
            points.append([_r(cx + w * radius * math.cos(angle)),
                           _r(cy + h * radius * math.sin(angle))])
        return [points]
    if kind == "check":
        return [[[x + 0.08 * w, y + 0.55 * h],
                 [x + 0.38 * w, y + 0.88 * h],
                 [x + 0.95 * w, y + 0.12 * h]]]
    if kind == "heart":
        points = []
        for i in range(41):
            t = 2 * math.pi * i / 40.0
            px = 16 * math.sin(t) ** 3
            py = 13 * math.cos(t) - 5 * math.cos(2 * t) \
                - 2 * math.cos(3 * t) - math.cos(4 * t)
            points.append([_r(cx + px / 34.0 * w),
                           _r(cy - py / 34.0 * h)])
        return [points]
    if kind == "cloud":
        return [_ellipse_points(cx, cy, w * 0.42, h * 0.30),
                _ellipse_points(x + 0.32 * w, y + 0.38 * h,
                                w * 0.22, h * 0.24)]
    if kind == "flower":
        strokes = [_ellipse_points(cx, cy, w * 0.12, h * 0.12)]
        for i in range(6):
            angle = i * math.pi / 3.0
            strokes.append(_ellipse_points(
                cx + w * 0.26 * math.cos(angle),
                cy + h * 0.26 * math.sin(angle), w * 0.15, h * 0.15,
                count=24))
        strokes.append([[cx, cy + 0.35 * h], [cx, y + h]])
        return strokes
    raise ValueError("drawing_craft: unknown doodle %r (want %s)"
                     % (kind, list(DOODLE_KINDS)))


def _wobble(points, seed, amp=1.6):
    """اهتزاز يد حتمي خفيف عمودي على اتجاه المسار."""
    if len(points) < 3 or amp <= 0:
        return [list(p) for p in points]
    out = []
    for i, point in enumerate(points):
        nxt = points[min(i + 1, len(points) - 1)]
        prv = points[max(i - 1, 0)]
        dx, dy = nxt[0] - prv[0], nxt[1] - prv[1]
        norm = math.hypot(dx, dy) or 1.0
        offset = amp * math.sin(seed * 1.7 + i * 0.9)
        out.append([_r(point[0] - dy / norm * offset),
                    _r(point[1] + dx / norm * offset)])
    return out


def whiteboard_doodle_plan(ops, board=(1600.0, 900.0), seed=0,
                           stroke_px_s=500.0):
    """عمليات سبورة JSON موقوتة: كتابة وأشكال وdoodle ومسح.

    كل عملية ``{op, id?, ...}``: write‏{text, at, size?,
    anchor?}، line‏{from, to}، rect‏{at, w, h}،
    ellipse‏{at, rx, ry}، path‏{points}،
    doodle‏{kind, at, w, h}، erase‏{target}. المدة من طول
    المسار وسرعة القلم، والكتابة من عدد الأحرف.
    """
    if not isinstance(ops, list) or not ops:
        raise ValueError("drawing_craft: ops must be a non-empty list")
    board_w = _pos(board[0], "board width")
    board_h = _pos(board[1], "board height")
    speed = _pos(stroke_px_s, "stroke_px_s")
    out, seen, clock = [], set(), 0.0
    for i, raw in enumerate(ops):
        if not isinstance(raw, dict) or raw.get("op") not in _OPS:
            raise ValueError("drawing_craft: ops[%d].op must be one "
                             "of %s" % (i, list(_OPS)))
        op = {"op": raw["op"], "id": str(raw.get("id", "op-%d" % i))}
        if op["id"] in seen:
            raise ValueError("drawing_craft: duplicate op id %r"
                             % op["id"])
        seen.add(op["id"])
        kind = op["op"]
        strokes = []
        if kind == "write":
            if not isinstance(raw.get("text"), str):
                raise ValueError("drawing_craft: write needs text")
            op["text"] = raw["text"]
            op["at"] = _point(raw.get("at"), "write.at")
            op["size"] = _pos(raw.get("size", 28), "write.size")
            if "anchor" in raw:
                anchor = raw["anchor"]
                if not isinstance(anchor, dict) \
                        or not isinstance(anchor.get("target"), str):
                    raise ValueError("drawing_craft: anchor.target")
                op["anchor"] = {"target": anchor["target"]}
                if "point" in anchor:
                    op["anchor"]["point"] = _point(anchor["point"],
                                                   "anchor.point")
            width = 0.6 * op["size"] * max(1, len(op["text"]))
            op["bbox"] = [op["at"][0], op["at"][1],
                          _r(op["at"][0] + width),
                          _r(op["at"][1] + op["size"])]
            duration = max(0.5, 0.06 * len(op["text"]))
        elif kind == "erase":
            if not isinstance(raw.get("target"), str) \
                    or not raw["target"]:
                raise ValueError("drawing_craft: erase needs target")
            op["target"] = raw["target"]
            op["bbox"] = None
            duration = 0.3
        else:
            if kind == "line":
                strokes = [[_point(raw.get("from"), "line.from"),
                            _point(raw.get("to"), "line.to")]]
            elif kind == "rect":
                at = _point(raw.get("at"), "rect.at")
                w = _pos(raw.get("w"), "rect.w")
                h = _pos(raw.get("h"), "rect.h")
                strokes = [[[at[0], at[1]], [_r(at[0] + w), at[1]],
                            [_r(at[0] + w), _r(at[1] + h)],
                            [at[0], _r(at[1] + h)], [at[0], at[1]]]]
            elif kind == "ellipse":
                at = _point(raw.get("at"), "ellipse.at")
                strokes = [_ellipse_points(
                    at[0], at[1], _pos(raw.get("rx"), "ellipse.rx"),
                    _pos(raw.get("ry"), "ellipse.ry"))]
            elif kind == "path":
                if not isinstance(raw.get("points"), list) \
                        or len(raw["points"]) < 2:
                    raise ValueError("drawing_craft: path needs "
                                     "2+ points")
                strokes = [[_point(p, "path point")
                            for p in raw["points"]]]
            else:  # doodle
                at = _point(raw.get("at"), "doodle.at")
                op["kind"] = raw.get("kind")
                strokes = _doodle_strokes(
                    op["kind"], at[0], at[1],
                    _pos(raw.get("w", 120), "doodle.w"),
                    _pos(raw.get("h", 120), "doodle.h"))
            strokes = [_wobble(s, seed + i * 3 + j)
                       for j, s in enumerate(strokes)]
            op["bbox"] = _bbox([p for s in strokes for p in s])
            length = sum(_polyline_length(s) for s in strokes)
            op["length_px"] = _r(length, 2)
            duration = max(0.1, length / speed)
        op["strokes"] = strokes
        op["start_s"] = _r(clock, 4)
        op["duration_s"] = _r(duration, 4)
        op["end_s"] = _r(clock + duration, 4)
        clock += duration
        out.append(op)
    by_id = {op["id"]: op for op in out}
    for op in out:
        if op["op"] == "erase" and op["target"] in by_id:
            op["bbox"] = by_id[op["target"]]["bbox"]
    return {"capability": "visual.whiteboard_doodle",
            "board": [_r(board_w), _r(board_h)], "ops": out,
            "duration_s": _r(clock, 4)}


def whiteboard_doodle_frame(plan, t):
    """حالة السبورة عند t: تقدّم كل عملية ومساراتها الجزئية."""
    moment = _num(t, "t")
    rows = []
    for op in plan["ops"]:
        if moment <= op["start_s"]:
            frac = 0.0
        elif moment >= op["end_s"]:
            frac = 1.0
        else:
            frac = (moment - op["start_s"]) / op["duration_s"]
        total = sum(_polyline_length(s) for s in op["strokes"])
        budget, visible = total * frac, []
        for stroke in op["strokes"]:
            length = _polyline_length(stroke)
            if budget >= length:
                visible.append(stroke)
                budget -= length
            elif budget > 0:
                visible.append(_partial_polyline(
                    stroke, budget / length if length else 0.0))
                budget = 0.0
            else:
                visible.append([])
        row = {"id": op["id"], "op": op["op"], "progress": _r(frac),
               "strokes": visible}
        if op["op"] == "write":
            row["visible_chars"] = int(round(len(op["text"]) * frac))
        rows.append(row)
    return {"t": _r(moment, 4), "ops": rows}


def whiteboard_doodle_check(plan):
    findings = []
    board_w, board_h = plan["board"]
    by_id = {op["id"]: op for op in plan["ops"]}
    for op in plan["ops"]:
        bbox = op.get("bbox")
        if bbox and (bbox[0] < 0 or bbox[1] < 0
                     or bbox[2] > board_w or bbox[3] > board_h):
            findings.append(_finding(
                "out-of-board", "warning",
                "العملية %s تخرج عن السبورة %s" % (op["id"], bbox)))
        if op["op"] == "write":
            if not op["text"].strip():
                findings.append(_finding("write-empty", "warning",
                                         "كتابة فارغة في %s" % op["id"]))
            anchor = op.get("anchor")
            if anchor:
                target = by_id.get(anchor["target"])
                if target is None or target["op"] == "erase":
                    findings.append(_finding(
                        "anchor-unknown", "error",
                        "مرساة %s تشير لهدف مجهول %r"
                        % (op["id"], anchor["target"])))
                elif "point" not in anchor:
                    findings.append(_finding(
                        "anchor-no-point", "error",
                        "مرساة %s بلا نقطة على الشكل" % op["id"]))
                elif target.get("bbox"):
                    px, py = anchor["point"]
                    x0, y0, x1, y1 = target["bbox"]
                    dx = max(x0 - px, 0.0, px - x1)
                    dy = max(y0 - py, 0.0, py - y1)
                    distance = math.hypot(dx, dy)
                    if distance > 35:
                        findings.append(_finding(
                            "anchor-far", "error",
                            "نص %s يبعد %.0f بكسل عن شكله"
                            % (op["id"], distance)))
                    elif distance > 20:
                        findings.append(_finding(
                            "anchor-loose", "warning",
                            "نص %s يبعد %.0f بكسل عن شكله"
                            % (op["id"], distance)))
        if op["op"] == "erase" and op["target"] not in by_id:
            findings.append(_finding(
                "erase-unknown", "error",
                "المسح %s يستهدف مجهولًا %r" % (op["id"], op["target"])))
    return _verdict(findings)


def whiteboard_doodle_report(plan):
    check = whiteboard_doodle_check(plan)
    lines = ["سبورة: %d عملية في %.2f ث على %.0f×%.0f — %s"
             % (len(plan["ops"]), plan["duration_s"], plan["board"][0],
                plan["board"][1],
                "تُسلَّم" if check["ok"] else "ممنوعة التسليم")]
    lines += ["[%s] %s" % (f["severity"], f["message"])
              for f in check["findings"]]
    return dict(plan, **check, text="\n".join(lines))


# ----------------------------------------------------- 6) بناء الشخصية

BUILD_STEPS = (
    ("story", "القصة في جملة واحدة أولًا"),
    ("action_line", "خط حركة واحد منساب"),
    ("big_shapes", "الكتل الكبيرة: كرة الرأس والجذع"),
    ("small_shapes", "أشكال أصغر داخلها: فك وبطن وأطراف"),
    ("details", "التفاصيل أخيرًا: عيون وأسنان وعلامات"),
    ("silhouette", "فحص الصورة الظلية بالأسود"),
    ("signature", "عنصر مميز واحد يحكي الشخصية"),
)

# قوى تعبير: دفع/سحب في فضاء الوجه (x يمين، y أعلى، بوحدة
# نصف قطر كرة الرأس) — الملامح تتبع القوى لا العكس.
EXPRESSION_FORCES = {
    "joy": {"left_cheek": (0.0, 0.28, "push"),
            "right_cheek": (0.0, 0.28, "push"),
            "mouth_left": (-0.24, 0.18, "pull"),
            "mouth_right": (0.24, 0.18, "pull"),
            "left_eye": (0.0, -0.08, "push"),
            "right_eye": (0.0, -0.08, "push")},
    "anger": {"left_brow": (0.18, -0.24, "pull"),
              "right_brow": (-0.18, -0.24, "pull"),
              "jaw": (0.0, -0.18, "push"),
              "mouth": (0.0, -0.14, "pull")},
    "surprise": {"jaw": (0.0, -0.38, "pull"),
                 "left_brow": (0.0, 0.28, "push"),
                 "right_brow": (0.0, 0.28, "push"),
                 "mouth": (0.0, -0.18, "pull")},
    "sadness": {"left_brow": (0.10, 0.28, "pull"),
                "right_brow": (-0.10, 0.28, "pull"),
                "mouth_left": (0.14, -0.24, "pull"),
                "mouth_right": (-0.14, -0.24, "pull")},
    "focus": {"left_brow": (0.14, -0.14, "pull"),
              "right_brow": (-0.14, -0.14, "pull"),
              "mouth": (0.0, -0.04, "pull")},
}

_DEFAULT_FEATURES = {
    "left_eye": (-0.35, 0.10), "right_eye": (0.35, 0.10),
    "left_brow": (-0.35, 0.32), "right_brow": (0.35, 0.32),
    "left_cheek": (-0.45, -0.25), "right_cheek": (0.45, -0.25),
    "mouth": (0.0, -0.45), "mouth_left": (-0.22, -0.45),
    "mouth_right": (0.22, -0.45), "jaw": (0.0, -0.85),
}


def character_build_plan(done=None, expression="joy", features=None,
                         strength=1.0, shapes=None, prop=None):
    """بناء شخصية بسبع خطوات وقوى تعبير وفحص مرآة وصورة ظلية.

    ``done`` مفاتيح الخطوات المنجزة (يجب أن تكون بادئة من
    الترتيب)، ``features`` نقاط ملامح ``{name: [x, y]}``،
    ``shapes`` كتل ``{name, bbox}`` لتداخل الصورة الظلية،
    ``prop`` العنصر المميز لخطوة التوقيع.
    """
    done = list(done or [])
    keys = [key for key, _ in BUILD_STEPS]
    for key in done:
        if key not in keys:
            raise ValueError("drawing_craft: unknown build step %r"
                             % (key,))
    if expression not in EXPRESSION_FORCES:
        raise ValueError("drawing_craft: unknown expression %r (want "
                         "%s)" % (expression, sorted(EXPRESSION_FORCES)))
    force_scale = _num(strength, "strength")
    if not 0 <= force_scale <= 2:
        raise ValueError("drawing_craft: strength in [0, 2]")
    source = features if features is not None else _DEFAULT_FEATURES
    if not isinstance(source, dict) or not source:
        raise ValueError("drawing_craft: features must be a dict")
    base = {str(name): _point(point, "features." + str(name))
            for name, point in source.items()}
    forces = EXPRESSION_FORCES[expression]
    moved = {}
    for name, point in base.items():
        dx, dy, _kind = forces.get(name, (0.0, 0.0, "none"))
        moved[name] = [_r(point[0] + dx * force_scale),
                       _r(point[1] + dy * force_scale)]
    asymmetry = []
    for name, point in moved.items():
        if name.startswith("left_"):
            twin = "right_" + name[5:]
            if twin in moved:
                asymmetry.append({
                    "pair": name[5:],
                    "gap": _r(abs(-point[0] - moved[twin][0])
                              + abs(point[1] - moved[twin][1]))})
    overlaps = []
    rows = []
    for i, shape in enumerate(shapes or []):
        if not isinstance(shape, dict) \
                or not isinstance(shape.get("bbox"), (list, tuple)) \
                or len(shape["bbox"]) != 4:
            raise ValueError("drawing_craft: shapes[%d].bbox" % i)
        bbox = [_num(v, "shape bbox") for v in shape["bbox"]]
        if bbox[2] <= bbox[0] or bbox[3] <= bbox[1]:
            raise ValueError("drawing_craft: shape bbox must have area")
        rows.append({"name": str(shape.get("name", "shape-%d" % i)),
                     "bbox": [_r(v) for v in bbox]})
    for i in range(len(rows)):
        for j in range(i + 1, len(rows)):
            a, b = rows[i]["bbox"], rows[j]["bbox"]
            ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
            iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
            inter = ix * iy
            union = ((a[2] - a[0]) * (a[3] - a[1])
                     + (b[2] - b[0]) * (b[3] - b[1]) - inter)
            overlaps.append({"a": rows[i]["name"], "b": rows[j]["name"],
                             "iou": _r(inter / union) if union else 0.0})
    in_order = done == keys[:len(done)] and len(set(done)) == len(done)
    return {"capability": "direct.character_build",
            "steps": [{"index": i, "key": key, "name_ar": name,
                       "done": key in done}
                      for i, (key, name) in enumerate(BUILD_STEPS)],
            "done": done, "in_order": in_order,
            "next_step": (keys[len(done)]
                          if in_order and len(done) < len(keys) else None),
            "expression": expression, "strength": force_scale,
            "forces": {name: {"dx": dx, "dy": dy, "kind": kind}
                       for name, (dx, dy, kind) in forces.items()},
            "features_before": base, "features_after": moved,
            "mirror_asymmetry": asymmetry,
            "shapes": rows, "silhouette_overlaps": overlaps,
            "prop": prop}


def character_build_check(plan):
    findings = []
    if not plan["in_order"]:
        findings.append(_finding(
            "steps-out-of-order", "error",
            "الخطوات المنجزة %s ليست بادئة من ترتيب البناء"
            % plan["done"]))
    if "signature" in plan["done"] and not plan.get("prop"):
        findings.append(_finding(
            "signature-no-prop", "warning",
            "خطوة التوقيع منجزة بلا عنصر مميز مذكور"))
    for pair in plan["mirror_asymmetry"]:
        if pair["gap"] > 0.15:
            findings.append(_finding(
                "mirror-asymmetry", "warning",
                "زوج %s غير متناظر في المرآة بفجوة %.2f"
                % (pair["pair"], pair["gap"])))
    for overlap in plan["silhouette_overlaps"]:
        if overlap["iou"] > 0.35:
            findings.append(_finding(
                "silhouette-overlap", "warning",
                "الكتلتان %s و%s تتداخلان %.0f%% في الصورة الظلية"
                % (overlap["a"], overlap["b"], overlap["iou"] * 100)))
    return _verdict(findings)


def character_build_report(plan):
    check = character_build_check(plan)
    lines = ["بناء الشخصية: %d/7 خطوات، تعبير %s، التالية %s — %s"
             % (len(plan["done"]), plan["expression"],
                plan["next_step"] or "اكتمل",
                "يُسلَّم" if check["ok"] else "ممنوع التسليم")]
    lines += ["[%s] %s" % (f["severity"], f["message"])
              for f in check["findings"]]
    return dict(plan, **check, text="\n".join(lines))


# -------------------------------------------------------- 7) مختبر اللوحة


def _median_cut(pixels, count):
    """قطع الوسيط: صناديق لون تنقسم على أوسع قناة حتى count."""
    boxes = [list(pixels)]
    while len(boxes) < count:
        splittable = [b for b in boxes if len(b) > 1 and max(
            max(p[c] for p in b) - min(p[c] for p in b)
            for c in range(3)) > 0]
        if not splittable:
            break
        box = max(splittable, key=lambda b: max(
            max(p[c] for p in b) - min(p[c] for p in b)
            for c in range(3)))
        channel = max(range(3), key=lambda c:
                      max(p[c] for p in box) - min(p[c] for p in box))
        box.sort(key=lambda p: p[channel])
        # القسمة عند أكبر فجوة في القناة قرب الوسيط، فلا تختلط
        # عناقيد لون نقية لمجرد اختلاف نسبها.
        mid = len(box) // 2
        low = max(1, len(box) // 10)
        high = min(len(box) - 1, len(box) - low)
        split = max(range(low, high + 1), key=lambda i: (
            box[i][channel] - box[i - 1][channel], -abs(i - mid)))
        boxes.remove(box)
        boxes.extend([box[:split], box[split:]])
    total = len(pixels)
    rows = []
    for box in boxes:
        rgb = [int(round(sum(p[c] for p in box) / len(box)))
               for c in range(3)]
        rows.append({"rgb": rgb, "hex": _rgb_to_hex(rgb),
                     "share": _r(len(box) / total)})
    rows.sort(key=lambda row: -row["share"])
    return rows


def relative_luminance(rgb):
    """إضاءة WCAG النسبية لقنوات sRGB."""
    def linear(channel):
        c = channel / 255.0
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (linear(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(rgb_a, rgb_b):
    """نسبة تباين WCAG بين لونين (1..21)."""
    lum_a, lum_b = relative_luminance(rgb_a), relative_luminance(rgb_b)
    lighter, darker = max(lum_a, lum_b), min(lum_a, lum_b)
    return (lighter + 0.05) / (darker + 0.05)


def _wcag_grade(ratio):
    return {"aa_normal": ratio >= 4.5, "aa_large": ratio >= 3.0,
            "aaa_normal": ratio >= 7.0, "aaa_large": ratio >= 4.5}


def palette_lab_plan(pixels=None, base=None, scheme="triadic", count=5,
                     light=(-0.5, 0.5, 0.7)):
    """مختبر لوحة: استخراج وتناغم وتباين WCAG ودراسة قيم.

    ``pixels`` عيّنات لون (hex أو RGB) تُستخرج منها لوحة
    بقطع الوسيط؛ ``base`` لون أساسي لتناغم ``scheme``.
    دراسة القيم: كرة Lambert مضيئة من ``light`` وسلّم تظليل
    للون الأساسي (القيم قبل اللون).
    """
    if pixels is None and base is None:
        raise ValueError("drawing_craft: palette lab needs pixels "
                         "or base")
    wanted = int(count)
    if not 1 <= wanted <= 12:
        raise ValueError("drawing_craft: count in 1..12")
    extracted = None
    if pixels is not None:
        if not isinstance(pixels, list) or not pixels:
            raise ValueError("drawing_craft: pixels must be a list")
        if len(pixels) > 20000:
            raise ValueError("drawing_craft: pixels capped at 20000")
        samples = [_rgb_value(p, "pixel") for p in pixels]
        extracted = _median_cut(samples, wanted)
    harmony = None
    base_rgb = None
    if base is not None:
        base_rgb = _rgb_value(base, "base")
        hue, sat, val = colorsys.rgb_to_hsv(
            *(c / 255.0 for c in base_rgb))
        scheme_plan = colour_scheme_plan(
            base_hue=hue * 360.0,
            scheme="dual" if scheme == "dual" else scheme,
            saturation=max(sat, 0.25), value=max(val, 0.35))
        harmony = scheme_plan["colours"]
        while len(harmony) < wanted:
            step = len(harmony)
            harmony.append(_colour_row(
                "extension-%d" % step, hue * 360.0 + 15.0 * step,
                max(sat, 0.25) * 0.8, max(val, 0.35) * 0.85))
        harmony = harmony[:wanted]
    palette = extracted if extracted is not None else [
        {"rgb": c["rgb"], "hex": c["hex"],
         "share": c.get("area_share")} for c in harmony]
    matrix = []
    for i, a in enumerate(palette):
        for j, b in enumerate(palette):
            if j <= i:
                continue
            ratio = contrast_ratio(a["rgb"], b["rgb"])
            matrix.append({"a": a["hex"], "b": b["hex"],
                           "ratio": _r(ratio, 2), **_wcag_grade(ratio)})
    text_choices = []
    for colour in palette:
        candidates = ["#111111", "#ffffff", "#f5f5f0", "#ffe9c4"]
        scored = [(contrast_ratio(colour["rgb"], _hex_to_rgb(c)), c)
                  for c in candidates]
        best_ratio, best = max(scored)
        text_choices.append({"background": colour["hex"],
                             "text": best, "ratio": _r(best_ratio, 2),
                             **_wcag_grade(best_ratio)})
    direction = [_num(v, "light") for v in light]
    norm = math.sqrt(sum(v * v for v in direction))
    if norm == 0:
        raise ValueError("drawing_craft: light must be non-zero")
    direction = [v / norm for v in direction]
    values = []
    grid = 9
    for iy in range(grid):
        for ix in range(grid):
            x = -1.0 + 2.0 * ix / (grid - 1)
            y = 1.0 - 2.0 * iy / (grid - 1)
            r2 = x * x + y * y
            if r2 > 1.0:
                continue
            z = math.sqrt(1.0 - r2)
            values.append(max(0.0, min(1.0, x * direction[0]
                                       + y * direction[1]
                                       + z * direction[2])))
    ramp_source = base_rgb or palette[0]["rgb"]
    ramp = []
    for value in (0.0, 0.25, 0.5, 0.75, 1.0):
        scale = 0.25 + 0.75 * value
        rgb = [int(round(c * scale)) for c in ramp_source]
        ramp.append({"value": value, "rgb": rgb,
                     "hex": _rgb_to_hex(rgb)})
    return {"capability": "look.palette_lab", "scheme": scheme,
            "extracted": extracted, "harmony": harmony,
            "palette": palette, "contrast_matrix": matrix,
            "text_choices": text_choices,
            "value_study": {"light": [_r(v) for v in direction],
                            "samples": len(values),
                            "min": _r(min(values)), "max": _r(max(values)),
                            "mean": _r(sum(values) / len(values)),
                            "ramp": ramp}}


def palette_lab_check(plan):
    findings = []
    hexes = [c["hex"] for c in plan["palette"]]
    if len(set(hexes)) != len(hexes):
        findings.append(_finding("duplicate-colours", "warning",
                                 "ألوان مكررة في اللوحة"))
    if plan.get("extracted"):
        total = sum(c["share"] for c in plan["extracted"])
        if abs(total - 1.0) > 0.02:
            findings.append(_finding("shares-sum", "error",
                                     "حصص الاستخراج لا تجمع إلى 1"))
    for choice in plan["text_choices"]:
        if not choice["aa_normal"]:
            findings.append(_finding(
                "text-contrast", "warning",
                "أفضل نص على %s تباينه %.2f دون AA"
                % (choice["background"], choice["ratio"])))
    study = plan["value_study"]
    if study["max"] - study["min"] < 0.5:
        findings.append(_finding(
            "value-range-narrow", "warning",
            "مدى قيم الكرة ضيّق: %.2f..%.2f"
            % (study["min"], study["max"])))
    return _verdict(findings)


def palette_lab_report(plan):
    check = palette_lab_check(plan)
    lines = ["مختبر اللوحة: %s؛ تباينات %d زوجًا؛ قيم الكرة %.2f..%.2f "
             "— %s" % ("، ".join(c["hex"] for c in plan["palette"]),
                       len(plan["contrast_matrix"]),
                       plan["value_study"]["min"],
                       plan["value_study"]["max"],
                       "يُسلَّم" if check["ok"] else "ممنوع التسليم")]
    lines += ["[%s] %s" % (f["severity"], f["message"])
              for f in check["findings"]]
    return dict(plan, **check, text="\n".join(lines))


# ---------------------------------------------------------- ربط السجل


def _handler(plan_fn, report_fn, allowed):
    def handle(payload):
        if not isinstance(payload, dict):
            raise ValueError("drawing_craft: payload must be a dict")
        unknown = set(payload) - set(allowed)
        if unknown:
            raise ValueError("drawing_craft: unknown keys %s"
                             % sorted(unknown))
        return report_fn(plan_fn(**payload))
    return handle


HANDLERS = {
    "visual.anatomy": _handler(
        anatomy_plan, anatomy_report,
        ("head_height", "head_width", "body_height", "origin", "face")),
    "visual.perspective": _handler(
        perspective_plan, perspective_report,
        ("width", "height", "horizon_y", "vp_left", "vp_right", "box",
         "grid_targets", "edges")),
    "look.colour_scheme": _handler(
        colour_scheme_plan, colour_scheme_report,
        ("base_hue", "base", "scheme", "hue_b", "saturation", "value",
         "width", "height", "shapes")),
    "visual.handwriting": _handler(
        handwriting_plan, handwriting_report,
        ("strokes", "bitmap", "speed_px_s", "min_width", "max_width",
         "gap_s", "step_px", "smooth")),
    "visual.whiteboard_doodle": _handler(
        whiteboard_doodle_plan, whiteboard_doodle_report,
        ("ops", "board", "seed", "stroke_px_s")),
    "direct.character_build": _handler(
        character_build_plan, character_build_report,
        ("done", "expression", "features", "strength", "shapes",
         "prop")),
    "look.palette_lab": _handler(
        palette_lab_plan, palette_lab_report,
        ("pixels", "base", "scheme", "count", "light")),
}
INFO = {
    "visual.anatomy": ("نسب رأس بثلاثيات وخمس عيون وجسم بثمانية رؤوس "
                       "ومثلث وجه",
                       "head_height?, head_width?, body_height?, "
                       "origin?, face?"),
    "visual.perspective": ("منظور بنقطتي تلاشٍ: أفق وصندوق وشبكة "
                           "وفحص تقارب الحواف",
                           "width?, height?, horizon_y?, vp_left?, "
                           "vp_right?, box?, grid_targets?, edges?"),
    "look.colour_scheme": ("مخطط لون ثنائي/تناغمي بقيم RGB وحصص "
                           "مساحة وأثلاث إطار",
                           "base_hue|base, scheme?, hue_b?, "
                           "saturation?, value?, width?, height?, "
                           "shapes?"),
    "visual.handwriting": ("ضربات خط يد بعرض متغير بالضغط وخط زمني "
                           "من مسارات أو bitmap",
                           "strokes|bitmap, speed_px_s?, min_width?, "
                           "max_width?, gap_s?, step_px?, smooth?"),
    "visual.whiteboard_doodle": ("عمليات سبورة JSON: كتابة وأشكال "
                                 "وdoodle ومسح موقوتة ومفحوصة",
                                 "ops, board?, seed?, stroke_px_s?"),
    "direct.character_build": ("بناء شخصية بسبع خطوات وقوى تعبير "
                               "وفحص مرآة وصورة ظلية",
                               "done?, expression?, features?, "
                               "strength?, shapes?, prop?"),
    "look.palette_lab": ("مختبر لوحة: استخراج بقطع الوسيط وتناغم "
                         "وتباين WCAG ودراسة قيم كرة",
                         "pixels|base, scheme?, count?, light?"),
}
