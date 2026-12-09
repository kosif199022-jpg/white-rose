"""حرفة الحركة: قوس وparallax وحلقات cel وإيماءة وضغط/تمدد.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة نماذج
القلم الحي (لا نسخ حرفي ولا استيراد):

* انحناء قوسي (نموذج arc_warp في motion_tracks.py): نقاط
  تُمدّد على قوس من أطوالها على الخط، المدى يُقيَّد إلى
  [1.8, 2.6] راديان، وكل مقطع يُفحص بخطأ الوتر (السهم)
  بحد 1.5 بكسل، والدوران مماس للقوس.
* حلقة parallax (نموذج parallax_loop_check وscene_layer_plan):
  الطبقة تُغلق حلقتها فقط حين تقطع في زمن الحلقة عددًا
  صحيحًا من البلاطات؛ وإلا تُقترح أقرب سرعتين تُغلقان.
* حلقة cel (نموذج cel_loop_plan): الممثل يعيد حركته
  بلا قفزة فقط حين يقسم عدد خلاياه طول الحلقة بالإطارات.
* فحص الصورة الظلية (نموذج silhouette_check في gesture.py):
  املأ الشكل أسود واسأل هل ما زال يُقرأ — التداخل بين
  الكتل ≤ 35٪، وكل كتلة ≥ 1.5٪ من اللوحة، والصورة
  الظلية بين 5٪ و80٪ من اللوحة. التنقيط هنا رياضيات
  خالصة بالمكتبة القياسية فقط (لا Pillow ولا NumPy).
* خط الحركة (نموذج line_of_action_flow): الانعطاف
  الأقصى بين مقاطع الهيكل أقل من 60 درجة، وخط S ينعطف
  (تغيّر إشارة الانحناء) وخط C ينحني باتجاه واحد.
* ضغط/تمدد مع حفظ المساحة (نموذج squash_stretch.py):
  التمديد في اتجاه يقابله تضييق في الآخر بنسبة عكسية،
  فالمساحة ثابتة تمامًا: (a/s) * (b*s) == a*b.

المكتبة القياسية فقط. كل شيء دالة حتمية في الزمن أو
في المدخلات: نفس المدخلات تعطي نفس الخطة دائمًا.
"""

import math
from collections import deque

# --- أرقام النموذج المدروس (قياسات، لا كود) ---
ARC_SPAN_MIN_RAD = 1.8        # قيد مدى القوس، حد أدنى
ARC_SPAN_MAX_RAD = 2.6        # قيد مدى القوس، حد أعلى
ARC_CHORD_TOLERANCE_PX = 1.5  # حد خطأ الوتر (السهم) بالبكسل
MAX_OVERLAP = 0.35            # أقصى تداخل بين كتلتين في الصورة الظلية
MIN_MASS_FRACTION = 0.015     # أصغر كتلة مقروءة كنسبة من اللوحة
SILHOUETTE_MIN = 0.05         # الصورة الظلية لا تقل عن 5٪ من اللوحة
SILHOUETTE_MAX = 0.80         # الصورة الظلية لا تزيد عن 80٪ من اللوحة
MAX_TURN_DEG = 60.0           # أقصى انعطاف في خط حركة سلس

KINDS = ("arc", "parallax", "cel", "gesture", "squash", "scene")


def _round(x):
    return round(float(x), 6)


def _clamp01(x):
    return min(1.0, max(0.0, float(x)))


def _smoothstep(u):
    u = _clamp01(u)
    return u * u * (3.0 - 2.0 * u)


def _point(pair, name):
    if (not isinstance(pair, (list, tuple)) or len(pair) != 2
            or not all(isinstance(v, (int, float))
                       and math.isfinite(v) for v in pair)):
        raise ValueError("motion_craft: %s must be [x, y] numbers" % name)
    return (float(pair[0]), float(pair[1]))


# ---------------------------------------------------------------------------
# 1) الانحناء القوسي
# ---------------------------------------------------------------------------

def _chord_sagitta(advance_px, radius_px):
    """سهم مقطع على القوس: انحراف الوتر عن القوس بالبكسل."""
    half = float(advance_px) / 2.0
    if half >= radius_px:
        return radius_px
    return radius_px - math.sqrt(radius_px * radius_px - half * half)


def arc_warp_plan(points, radius_px, center=(0.0, 0.0),
                  start_angle_rad=-math.pi / 2, direction=1,
                  span_rad=None):
    """مدّ نقاطًا على قوس.

    ``points`` قائمة ``(x, y)``: ‏x‏ المسافة على خط الأساس
    من أول نقطة، و‏y‏ الإزاحة الشعاعية عن القوس (موجبة
    للخارج). المدى الطبيعي (الطول الكلي / نصف القطر)
    يُقيَّد إلى [1.8, 2.6] راديان، وتُمدَّد المسافات
    بانتظام (tracking) ليملأ النص المدى بالضبط. كل
    نقطة تدور مماسًا للقوس: الدوران = الزاوية + 90°
    في اتجاه السير.
    """
    if not isinstance(points, (list, tuple)) or len(points) < 2:
        raise ValueError("motion_craft arc: at least 2 points are required")
    pts = [_point(p, "arc point") for p in points]
    xs = [p[0] for p in pts]
    if any(b < a for a, b in zip(xs, xs[1:])):
        raise ValueError("motion_craft arc: point x must not decrease")
    if float(radius_px) <= 0:
        raise ValueError("motion_craft arc: radius_px must be > 0")
    if direction not in (1, -1):
        raise ValueError("motion_craft arc: direction must be 1 or -1")
    cx, cy = _point(center, "arc center")
    radius = float(radius_px)
    total = xs[-1] - xs[0]
    if total <= 0:
        raise ValueError("motion_craft arc: points must span some length")
    natural_span = total / radius
    requested = float(span_rad) if span_rad is not None else natural_span
    span = max(ARC_SPAN_MIN_RAD, min(ARC_SPAN_MAX_RAD, requested))
    scale = span / natural_span
    warped = []
    for (x, y), raw_x in zip(pts, xs):
        s = (raw_x - xs[0]) * scale
        angle = float(start_angle_rad) + direction * s / radius
        r = radius + y
        warped.append({
            "x": _round(cx + r * math.cos(angle)),
            "y": _round(cy + r * math.sin(angle)),
            "angle_rad": _round(angle),
            "rotation_deg": _round(math.degrees(angle) + 90.0 * direction),
            "offset_y": y,
            "arc_length": _round(s),
        })
    sagittas = []
    for a, b in zip(warped, warped[1:]):
        sagittas.append(_round(_chord_sagitta(b["arc_length"]
                                              - a["arc_length"], radius)))
    return {
        "kind": "arc",
        "radius_px": radius,
        "center": [cx, cy],
        "direction": direction,
        "start_angle_rad": float(start_angle_rad),
        "span_rad": _round(span),
        "span_requested_rad": _round(requested),
        "span_clamped": span != requested,
        "tracking_scale": _round(scale),
        "total_length_px": _round(total),
        "points": warped,
        "chord_sagitta_px": sagittas,
    }


def arc_warp_check(plan):
    """افحص خطة قوس: المدى، النقاط على الدائرة، السهم، المماس."""
    findings = []
    span = plan.get("span_rad")
    if span is None or not ARC_SPAN_MIN_RAD - 1e-9 <= span \
            <= ARC_SPAN_MAX_RAD + 1e-9:
        findings.append({"code": "arc-span", "severity": "error",
                         "message": "مدى القوس %.3f راديان خارج "
                                    "[%.1f, %.1f]"
                                    % (span if span is not None
                                       else float("nan"),
                                       ARC_SPAN_MIN_RAD,
                                       ARC_SPAN_MAX_RAD)})
    radius = plan.get("radius_px") or 0
    cx, cy = plan.get("center") or (0.0, 0.0)
    direction = plan.get("direction", 1)
    pts = plan.get("points") or []
    angles = [p["angle_rad"] for p in pts]
    for a, b in zip(angles, angles[1:]):
        if direction == 1 and not b > a:
            findings.append({"code": "arc-angles", "severity": "error",
                             "message": "زوايا القوس لا تتزايد في "
                                        "اتجاه السير"})
            break
        if direction == -1 and not b < a:
            findings.append({"code": "arc-angles", "severity": "error",
                             "message": "زوايا القوس لا تتناقص في "
                                        "اتجاه السير"})
            break
    for i, p in enumerate(pts):
        dist = math.hypot(p["x"] - cx, p["y"] - cy)
        want = radius + p["offset_y"]
        if abs(dist - want) > 1e-4:
            findings.append({"code": "arc-off-circle", "severity": "error",
                             "message": "النقطة %d ليست على الدائرة "
                                        "(بعد %.3f بدل %.3f)"
                                        % (i, dist, want)})
            break
        want_rot = math.degrees(p["angle_rad"]) + 90.0 * direction
        if abs(p["rotation_deg"] - want_rot) > 1e-4:
            findings.append({"code": "arc-rotation", "severity": "error",
                             "message": "دوران النقطة %d ليس مماسًا "
                                        "للقوس" % i})
            break
    for i, sag in enumerate(plan.get("chord_sagitta_px") or []):
        if sag > ARC_CHORD_TOLERANCE_PX + 1e-9:
            findings.append({"code": "arc-chord", "severity": "error",
                             "message": "سهم المقطع %d هو %.2f بكسل، "
                                        "أكثر من %.1f"
                                        % (i, sag,
                                           ARC_CHORD_TOLERANCE_PX)})
            break
    errors = sum(1 for f in findings if f["severity"] == "error")
    return {"ok": errors == 0, "errors": errors,
            "warnings": len(findings) - errors, "findings": findings}


# ---------------------------------------------------------------------------
# 2) حلقة parallax
# ---------------------------------------------------------------------------

def parallax_plan(layers, loop_s, viewport_w=1080,
                  camera_speed_px_s=0.0):
    """خطط طبقات parallax لحلقة مدتها loop_s ثوانٍ.

    كل طبقة: ``name`` و``width`` (عرض البلاطة بالبكسل)
    و``parallax`` (0 = سماء ثابتة، 1 = تتحرك مع الكاميرا،
    وأكثر من 1 للمقدمة) و``speed`` (بكسل/ثانية). الطبقة
    تُغلق حلقتها فقط حين تقطع في زمن الحلقة عددًا صحيحًا
    من البلاطات؛ وإلا تُقترح أقرب سرعتين تُغلقان.
    """
    if float(loop_s) <= 0:
        raise ValueError("motion_craft parallax: loop_s must be > 0")
    if int(viewport_w) <= 0:
        raise ValueError("motion_craft parallax: viewport_w must be > 0")
    entries, seen = [], set()
    for i, layer in enumerate(layers or []):
        if not isinstance(layer, dict):
            raise ValueError("motion_craft parallax: layer %d must be "
                             "a dict" % i)
        name = str(layer.get("name") or "").strip()
        if not name or name in seen:
            raise ValueError("motion_craft parallax: duplicate or "
                             "missing layer name %r" % name)
        seen.add(name)
        width = float(layer.get("width", 0))
        speed = float(layer.get("speed", 0))
        parallax = float(layer.get("parallax", 1.0))
        if width <= 0:
            raise ValueError("motion_craft parallax: layer %r needs "
                             "width > 0" % name)
        if not 0.0 <= parallax <= 2.0:
            raise ValueError("motion_craft parallax: layer %r "
                             "parallax must be in 0..2" % name)
        travel = speed * float(loop_s)
        tiles_exact = travel / width
        nearest = round(tiles_exact)
        closes = abs(tiles_exact - nearest) < 1e-9
        fixes = ()
        if not closes:
            lo, hi = math.floor(tiles_exact), math.ceil(tiles_exact)
            fixes = tuple(sorted({_round(n * width / float(loop_s))
                                  for n in (lo, hi)}))
        repeat = bool(layer.get("repeat", True))
        tiles = int(viewport_w // width) + 2 if repeat else 1
        entries.append({"name": name, "width": _round(width),
                        "parallax": _round(parallax),
                        "speed": _round(speed),
                        "y": _round(float(layer.get("y", 0))),
                        "z": layer.get("z", i), "order": i,
                        "repeat": repeat, "tiles": tiles,
                        "travel_px": _round(travel),
                        "tiles_exact": _round(tiles_exact),
                        "closes": closes,
                        "remainder_px": _round(travel
                                               - nearest * width),
                        "fix_speeds": fixes})
    if not entries:
        raise ValueError("motion_craft parallax: at least one layer "
                         "is required")
    entries.sort(key=lambda e: (e["z"], e["order"]))
    return {"kind": "parallax", "loop_s": float(loop_s),
            "viewport_w": int(viewport_w),
            "camera_speed_px_s": float(camera_speed_px_s),
            "layers": entries}


def parallax_frame(plan, camera_x):
    """مواضع البلاطات لكل طبقة عند موضع كاميرا camera_x."""
    out = []
    for layer in plan["layers"]:
        offset = -float(camera_x) * layer["parallax"]
        if layer["repeat"]:
            start = offset % layer["width"] - layer["width"]
            xs = [_round(start + k * layer["width"])
                  for k in range(layer["tiles"])]
        else:
            xs = [_round(offset)]
        out.append({"name": layer["name"], "y": layer["y"], "xs": xs})
    return {"camera_x": _round(float(camera_x)), "layers": out}


def parallax_check(plan):
    """افحص حلقة parallax: كل طبقة تُغلق بلا قفزة عند الوصلة."""
    findings = []
    for layer in plan.get("layers") or []:
        if not layer["closes"]:
            findings.append({"code": "parallax-open", "severity": "error",
                             "layer": layer["name"],
                             "message": "طبقة %s تقطع %.3f بلاطة في "
                                        "الحلقة (باقٍ %.2f بكسل)؛ "
                                        "أقرب سرعتين تُغلقان: %s"
                                        % (layer["name"],
                                           layer["tiles_exact"],
                                           layer["remainder_px"],
                                           list(layer["fix_speeds"]))})
    errors = sum(1 for f in findings if f["severity"] == "error")
    return {"ok": errors == 0, "errors": errors,
            "warnings": len(findings) - errors, "findings": findings}


# ---------------------------------------------------------------------------
# 3) حلقة cel
# ---------------------------------------------------------------------------

def cel_loop_plan(loop_frames, actors):
    """خطط حلقة cel: كل ممثل يعيد خلاياه بلا قفزة.

    الممثل يعيد حركته نظيفًا فقط حين يقسم عدد خلاياه
    طول الحلقة بالإطارات؛ وإلا تُقترح أقرب طولي حلقة
    يقسمهما العدد.
    """
    loop_frames = int(loop_frames)
    if loop_frames <= 0:
        raise ValueError("motion_craft cel: loop_frames must be > 0")
    entries, seen = [], set()
    for actor in actors or []:
        if not isinstance(actor, dict):
            raise ValueError("motion_craft cel: actor must be a dict")
        name = str(actor.get("name") or "").strip()
        if not name or name in seen:
            raise ValueError("motion_craft cel: duplicate or missing "
                             "actor name %r" % name)
        seen.add(name)
        cels = int(actor.get("cels", 0))
        if cels <= 0:
            raise ValueError("motion_craft cel: actor %r needs "
                             "cels > 0" % name)
        closes = loop_frames % cels == 0
        fixes = ()
        if not closes:
            below = (loop_frames // cels) * cels
            above = below + cels
            fixes = tuple(n for n in (below, above) if n > 0)
        entries.append({"name": name, "cels": cels, "closes": closes,
                        "cycles": _round(loop_frames / cels),
                        "frames_per_cel": _round(loop_frames / cels),
                        "fix_loop_frames": fixes})
    if not entries:
        raise ValueError("motion_craft cel: at least one actor "
                         "is required")
    return {"kind": "cel", "loop_frames": loop_frames,
            "actors": entries}


def cel_loop_frame(plan, frame):
    """خلية كل ممثل في الإطار frame (يلتف داخل الحلقة)."""
    frame = int(frame)
    loop = plan["loop_frames"]
    wrapped = frame % loop
    out = {}
    for actor in plan["actors"]:
        out[actor["name"]] = (wrapped * actor["cels"]) // loop
    return {"frame": frame, "wrapped_frame": wrapped, "cels": out}


def cel_loop_check(plan):
    """افحص حلقة cel: كل ممثل يُغلق، والإطار الأخير = الأول."""
    findings = []
    for actor in plan.get("actors") or []:
        if not actor["closes"]:
            findings.append({"code": "cel-open", "severity": "error",
                             "actor": actor["name"],
                             "message": "الممثل %s له %d خلية في "
                                        "حلقة %d إطارًا (%.2f دورة)؛ "
                                        "أقرب طولي حلقة يُغلقان: %s"
                                        % (actor["name"], actor["cels"],
                                           plan["loop_frames"],
                                           actor["cycles"],
                                           list(actor["fix_loop_frames"]))})
    first = cel_loop_frame(plan, 0)["cels"]
    last = cel_loop_frame(plan, plan["loop_frames"])["cels"]
    if first != last:
        findings.append({"code": "cel-jump", "severity": "error",
                         "message": "الإطار الأخير لا يساوي الأول؛ "
                                    "الحلقة تقفز عند الوصلة"})
    errors = sum(1 for f in findings if f["severity"] == "error")
    return {"ok": errors == 0, "errors": errors,
            "warnings": len(findings) - errors, "findings": findings}


# ---------------------------------------------------------------------------
# 4) الإيماءة: الصورة الظلية + خط الحركة
# ---------------------------------------------------------------------------

def _rasterize_mass(mass, size):
    """قناع ثنائي لكتلة واحدة على لوحة size (w, h) — تنقيط خالص."""
    w, h = int(size[0]), int(size[1])
    mask = bytearray(w * h)
    kind = mass.get("kind")
    if kind == "rectangle":
        x0, y0, x1, y1 = [int(v) for v in mass["bbox"]]
        for py in range(max(0, y0), min(h, y1)):
            for px in range(max(0, x0), min(w, x1)):
                mask[py * w + px] = 1
    elif kind == "ellipse":
        x0, y0, x1, y1 = [float(v) for v in mass["bbox"]]
        cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        rx, ry = (x1 - x0) / 2.0, (y1 - y0) / 2.0
        if rx <= 0 or ry <= 0:
            raise ValueError("motion_craft gesture: ellipse needs a "
                             "non-empty bbox")
        for py in range(max(0, int(math.floor(y0))),
                        min(h, int(math.ceil(y1)))):
            for px in range(max(0, int(math.floor(x0))),
                            min(w, int(math.ceil(x1)))):
                dx = (px + 0.5 - cx) / rx
                dy = (py + 0.5 - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    mask[py * w + px] = 1
    elif kind == "polygon":
        pts = [_point(p, "polygon point")
               for p in mass.get("points") or []]
        if len(pts) < 3:
            raise ValueError("motion_craft gesture: polygon needs "
                             "at least 3 points")
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        for py in range(max(0, int(math.floor(min(ys)))),
                        min(h, int(math.ceil(max(ys))))):
            for px in range(max(0, int(math.floor(min(xs)))),
                            min(w, int(math.ceil(max(xs))))):
                x, y = px + 0.5, py + 0.5
                inside = False
                for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
                    if (ay > y) != (by > y):
                        xin = ax + (y - ay) * (bx - ax) / (by - ay)
                        if x < xin:
                            inside = not inside
                if inside:
                    mask[py * w + px] = 1
    else:
        raise ValueError("motion_craft gesture: unknown mass kind %r"
                         % (kind,))
    return mask


def _connected_components(mask, w, h):
    """عدد المكونات المتصلة (4-اتجاهات) في قناع ثنائي — BFS."""
    seen = bytearray(w * h)
    count = 0
    for start in range(w * h):
        if not mask[start] or seen[start]:
            continue
        count += 1
        queue = deque([start])
        seen[start] = 1
        while queue:
            cur = queue.popleft()
            cy, cx = divmod(cur, w)
            for ny, nx in ((cy - 1, cx), (cy + 1, cx),
                           (cy, cx - 1), (cy, cx + 1)):
                if 0 <= ny < h and 0 <= nx < w:
                    nxt = ny * w + nx
                    if mask[nxt] and not seen[nxt]:
                        seen[nxt] = 1
                        queue.append(nxt)
    return count


def silhouette_check(masses, size=(200, 150), max_overlap=MAX_OVERLAP,
                     min_mass_fraction=MIN_MASS_FRACTION):
    """اختبار الصورة الظلية: املأ الشكل أسود، هل ما زال يُقرأ؟

    ``masses`` كتل بناء: ``{"kind": "ellipse"|"rectangle"|"polygon",
    "bbox": [x0,y0,x1,y1]}`` أو ``"points": [[x,y],...]``.
    تُقرأ الصورة حين لا تندمج كتلتان أكثر من 35٪، وكل
    كتلة كبيرة بما يكفي، والصورة الظلية تملأ جزءًا
    معقولًا من اللوحة (5٪–80٪).
    """
    if not isinstance(masses, (list, tuple)) or not masses:
        raise ValueError("motion_craft gesture: at least one mass "
                         "is required")
    w, h = int(size[0]), int(size[1])
    if w <= 0 or h <= 0:
        raise ValueError("motion_craft gesture: size must be positive")
    masks = [_rasterize_mass(m, (w, h)) for m in masses]
    total = float(w * h)
    areas = [sum(m) for m in masks]
    combined = bytearray(w * h)
    for m in masks:
        for i, v in enumerate(m):
            if v:
                combined[i] = 1
    worst_overlap = 0.0
    worst_pair = None
    for i in range(len(masks)):
        for j in range(i + 1, len(masks)):
            smaller = min(areas[i], areas[j])
            if smaller:
                overlap = sum(1 for a, b in zip(masks[i], masks[j])
                              if a and b) / smaller
                if overlap > worst_overlap:
                    worst_overlap, worst_pair = overlap, (i, j)
    fraction = sum(combined) / total
    legible = (
        worst_overlap <= max_overlap
        and all(a >= min_mass_fraction * total for a in areas)
        and SILHOUETTE_MIN <= fraction <= SILHOUETTE_MAX
    )
    return {
        "areas": areas,
        "worst_overlap": _round(worst_overlap),
        "worst_pair": worst_pair,
        "silhouette_fraction": _round(fraction),
        "components": _connected_components(combined, w, h),
        "legible": legible,
    }


def _curvature_sign_changes(pts):
    """عدد مرات تغيّر إشارة انحناء منحنى — فروق محدودة خالصة."""
    n = len(pts)
    if n < 3:
        return 0, 0.0
    dx, dy, ddx, ddy = [], [], [], []
    for i in range(n):
        if i == 0:
            dx.append(pts[1][0] - pts[0][0])
            dy.append(pts[1][1] - pts[0][1])
        elif i == n - 1:
            dx.append(pts[-1][0] - pts[-2][0])
            dy.append(pts[-1][1] - pts[-2][1])
        else:
            dx.append((pts[i + 1][0] - pts[i - 1][0]) / 2.0)
            dy.append((pts[i + 1][1] - pts[i - 1][1]) / 2.0)
    for i in range(n):
        if i == 0:
            ddx.append(dx[1] - dx[0])
            ddy.append(dy[1] - dy[0])
        elif i == n - 1:
            ddx.append(dx[-1] - dx[-2])
            ddy.append(dy[-1] - dy[-2])
        else:
            ddx.append((dx[i + 1] - dx[i - 1]) / 2.0)
            ddy.append((dy[i + 1] - dy[i - 1]) / 2.0)
    kappas = []
    for i in range(n):
        denom = (dx[i] ** 2 + dy[i] ** 2) ** 1.5
        kappas.append((dx[i] * ddy[i] - dy[i] * ddx[i]) / denom
                      if denom > 0 else 0.0)
    scale = max((abs(k) for k in kappas), default=0.0)
    signs = [0 if abs(k) < 1e-3 * scale else (1 if k > 0 else -1)
             for k in kappas]
    nonzero = [s for s in signs if s != 0]
    changes = sum(1 for a, b in zip(nonzero, nonzero[1:]) if a != b)
    return changes, scale


def gesture_flow_check(points):
    """افحص انسياب هيكل على خط حركة: زوايا الانعطاف.

    الخط السلس ينعطف بلطف: أقصى انعطاف بين مقطعين
    متتاليين أقل من 60 درجة. يُصنَّف الخط أيضًا:
    ``s`` ينعطف (تغيّر إشارة الانحناء)، ``c`` ينحني
    باتجاه واحد، ``line`` شبه مستقيم.
    """
    pts = [_point(p, "skeleton point") for p in points or []]
    if len(pts) < 3:
        return {"max_turn_deg": 0.0, "mean_turn_deg": 0.0,
                "smooth": True, "curve": "line",
                "curvature_sign_changes": 0}
    turns = []
    for i in range(1, len(pts) - 1):
        ax, ay = pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]
        bx, by = pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]
        na, nb = math.hypot(ax, ay), math.hypot(bx, by)
        if na == 0 or nb == 0:
            continue
        cosang = max(-1.0, min(1.0, (ax * bx + ay * by) / (na * nb)))
        turns.append(math.degrees(math.acos(cosang)))
    changes, scale = _curvature_sign_changes(pts)
    if changes >= 1:
        curve = "s"
    elif scale > 0:
        curve = "c"
    else:
        curve = "line"
    worst = max(turns) if turns else 0.0
    return {"max_turn_deg": _round(worst),
            "mean_turn_deg": _round(sum(turns) / len(turns))
            if turns else 0.0,
            "smooth": worst < MAX_TURN_DEG,
            "curve": curve,
            "curvature_sign_changes": changes}


def gesture_plan(masses, skeleton=None, size=(200, 150)):
    """خطط إيماءة: صورة ظلية + خط حركة (أحدهما يكفي)."""
    if masses is None and skeleton is None:
        raise ValueError("motion_craft gesture: masses or skeleton "
                         "is required")
    plan = {"kind": "gesture", "size": [int(size[0]), int(size[1])]}
    if masses is not None:
        plan["silhouette"] = silhouette_check(masses, size)
        plan["masses"] = masses
    if skeleton is not None:
        plan["flow"] = gesture_flow_check(skeleton)
        plan["skeleton"] = [[_round(x), _round(y)]
                            for x, y in
                            [_point(p, "skeleton point")
                             for p in skeleton]]
    return plan


def gesture_check(plan):
    """افحص إيماءة: الصورة الظلية تُقرأ، وخط الحركة سلس."""
    findings = []
    sil = plan.get("silhouette")
    if sil is not None and not sil["legible"]:
        if sil["worst_overlap"] > MAX_OVERLAP:
            findings.append({"code": "silhouette-overlap",
                             "severity": "error",
                             "message": "كتلتان تندمجان بنسبة %.0f%% "
                                        "(الحد %.0f%%)؛ الصورة "
                                        "الظلية كتلة واحدة لا تُقرأ"
                                        % (sil["worst_overlap"] * 100,
                                           MAX_OVERLAP * 100)})
        tiny = [i for i, a in enumerate(sil["areas"])
                if a < MIN_MASS_FRACTION * plan["size"][0]
                * plan["size"][1]]
        if tiny:
            findings.append({"code": "silhouette-tiny-mass",
                             "severity": "error",
                             "message": "كتلة %s أصغر من %.1f%% من "
                                        "اللوحة؛ لا تُرى في الصورة "
                                        "الظلية" % (tiny,
                                                    MIN_MASS_FRACTION
                                                    * 100)})
        if not SILHOUETTE_MIN <= sil["silhouette_fraction"] \
                <= SILHOUETTE_MAX:
            findings.append({"code": "silhouette-fraction",
                             "severity": "error",
                             "message": "الصورة الظلية تملأ %.0f%% من "
                                        "اللوحة (المطلوب %.0f%%–%.0f%%)"
                                        % (sil["silhouette_fraction"]
                                           * 100,
                                           SILHOUETTE_MIN * 100,
                                           SILHOUETTE_MAX * 100)})
    flow = plan.get("flow")
    if flow is not None and not flow["smooth"]:
        findings.append({"code": "gesture-flow-sharp",
                         "severity": "warning",
                         "message": "خط الحركة ينعطف %.1f درجة "
                                    "(الحد %.0f)؛ الإيماءة مكسورة"
                                    % (flow["max_turn_deg"],
                                       MAX_TURN_DEG)})
    errors = sum(1 for f in findings if f["severity"] == "error")
    return {"ok": errors == 0, "errors": errors,
            "warnings": len(findings) - errors, "findings": findings}


# ---------------------------------------------------------------------------
# 5) ضغط/تمدد مع حفظ المساحة
# ---------------------------------------------------------------------------

def squash_stretch_axes(width, height, stretch):
    """شدّ شكلًا بمقدار stretch مع حفظ المساحة تمامًا.

    ‏stretch > 1‏ أطول وأضيق، و‏stretch < 1‏ أعرض
    وأقصر؛ لأن (w/s) * (h*s) == w*h فالمساحة لا تتغير.
    """
    s = float(stretch)
    if s <= 0:
        raise ValueError("motion_craft squash: stretch must be > 0")
    return (_round(float(width) / s), _round(float(height) * s))


def squash_stretch_sample(steps, t):
    """قيمة الضغط/التمدد في اللحظة t من خطوات موقّتة.

    خطوات ``{"t", "stretch"}`` مرتبة زمنيًا؛ بين خطوتين
    انتقال smoothstep، وقبل الأولى وبعد الأخيرة ثبات.
    """
    ordered = sorted(steps, key=lambda s: float(s["t"]))
    t = float(t)
    if t <= ordered[0]["t"]:
        return float(ordered[0]["stretch"])
    if t >= ordered[-1]["t"]:
        return float(ordered[-1]["stretch"])
    for a, b in zip(ordered, ordered[1:]):
        if a["t"] <= t <= b["t"]:
            u = _smoothstep((t - a["t"]) / (b["t"] - a["t"]))
            return float(a["stretch"]) + (
                float(b["stretch"]) - float(a["stretch"])) * u
    return float(ordered[-1]["stretch"])


def squash_stretch_plan(width, height, steps, fps=30, duration_s=None):
    """خطط ضغطًا/تمددًا موقّتًا لشكل عرضه width وارتفاعه height."""
    if float(width) <= 0 or float(height) <= 0:
        raise ValueError("motion_craft squash: width and height must "
                         "be > 0")
    if int(fps) <= 0:
        raise ValueError("motion_craft squash: fps must be positive")
    if not isinstance(steps, (list, tuple)) or not steps:
        raise ValueError("motion_craft squash: at least one step "
                         "is required")
    norm = []
    prev_t = None
    for i, step in enumerate(steps):
        if not isinstance(step, dict):
            raise ValueError("motion_craft squash: step %d must be "
                             "a dict" % i)
        t = float(step.get("t", 0))
        s = float(step.get("stretch", 1.0))
        if s <= 0:
            raise ValueError("motion_craft squash: step %d stretch "
                             "must be > 0" % i)
        if prev_t is not None and t <= prev_t:
            raise ValueError("motion_craft squash: step times must "
                             "increase")
        prev_t = t
        norm.append({"t": _round(t), "stretch": _round(s)})
    if duration_s is None:
        duration_s = norm[-1]["t"]
    if float(duration_s) <= 0 or float(duration_s) < norm[-1]["t"]:
        raise ValueError("motion_craft squash: duration_s must cover "
                         "the last step")
    return {"kind": "squash", "width": float(width),
            "height": float(height), "steps": norm,
            "fps": int(fps), "duration_s": float(duration_s),
            "area": _round(float(width) * float(height))}


def squash_stretch_frame(plan, t):
    """أبعاد الشكل في اللحظة t — المساحة ثابتة بالبناء."""
    stretch = squash_stretch_sample(plan["steps"], t)
    w, h = squash_stretch_axes(plan["width"], plan["height"], stretch)
    return {"t": _round(float(t)), "stretch": _round(stretch),
            "width": w, "height": h,
            "area": _round(w * h)}


def squash_stretch_check(plan):
    """افحص ضغطًا/تمددًا: المساحة محفوظة في كل إطار."""
    findings = []
    fps = plan["fps"]
    frames = max(int(round(plan["duration_s"] * fps)), 1)
    worst = 0.0
    for i in range(frames + 1):
        frame = squash_stretch_frame(plan, i / fps)
        drift = abs(frame["area"] - plan["area"]) / plan["area"]
        worst = max(worst, drift)
    # الأبعاد تُقرَّب إلى 6 خانات عشرية، فضجيج التقريب وحده
    # يحرّك المساحة حتى ~1e-8 نسبيًا؛ الحد 1e-6 ما زال صارمًا.
    if worst > 1e-6:
        findings.append({"code": "squash-area", "severity": "error",
                         "message": "المساحة تنحرف بنسبة %.2e في "
                                    "الإطارات" % worst})
    errors = sum(1 for f in findings if f["severity"] == "error")
    return {"ok": errors == 0, "errors": errors,
            "warnings": len(findings) - errors, "findings": findings,
            "frames": frames, "max_area_drift": worst}


# ---------------------------------------------------------------------------
# خطة موحدة: مشهد كامل
# ---------------------------------------------------------------------------

_SECTION_PLANNERS = {
    "arc": lambda s: arc_warp_plan(
        s["points"], s["radius_px"], s.get("center", (0.0, 0.0)),
        s.get("start_angle_rad", -math.pi / 2),
        s.get("direction", 1), s.get("span_rad")),
    "parallax": lambda s: parallax_plan(
        s["layers"], s["loop_s"], s.get("viewport_w", 1080),
        s.get("camera_speed_px_s", 0.0)),
    "cel": lambda s: cel_loop_plan(s["loop_frames"], s["actors"]),
    "gesture": lambda s: gesture_plan(
        s.get("masses"), s.get("skeleton"), s.get("size", (200, 150))),
    "squash": lambda s: squash_stretch_plan(
        s["width"], s["height"], s["steps"], s.get("fps", 30),
        s.get("duration_s")),
}

_SECTION_CHECKERS = {
    "arc": arc_warp_check,
    "parallax": parallax_check,
    "cel": cel_loop_check,
    "gesture": gesture_check,
    "squash": squash_stretch_check,
}


def motion_craft_plan(spec):
    """خطط حركة كاملة من مواصفة بأقسام اختيارية.

    ``spec`` قاموس فيه ``fps`` و``duration_s`` وأي من
    الأقسام: ``arc`` و``parallax`` و``cel`` و``gesture``
    و``squash`` — كل قسم بمدخلات مخطِّطه. المدة
    الافتراضية أطول مدة بين الأقسام الموقّتة.
    """
    if not isinstance(spec, dict) or not spec:
        raise ValueError("motion_craft: a non-empty spec dict "
                         "is required")
    fps = int(spec.get("fps", 30))
    if fps <= 0:
        raise ValueError("motion_craft: fps must be positive")
    sections = {}
    for kind in ("arc", "parallax", "cel", "gesture", "squash"):
        if kind in spec:
            if not isinstance(spec[kind], dict):
                raise ValueError("motion_craft: section %r must be "
                                 "a dict" % kind)
            sections[kind] = _SECTION_PLANNERS[kind](spec[kind])
    if not sections:
        raise ValueError("motion_craft: at least one section "
                         "(arc/parallax/cel/gesture/squash) is required")
    duration = spec.get("duration_s")
    if duration is None:
        candidates = [1.0]
        if "parallax" in sections:
            candidates.append(sections["parallax"]["loop_s"])
        if "cel" in sections:
            candidates.append(sections["cel"]["loop_frames"] / fps)
        if "squash" in sections:
            candidates.append(sections["squash"]["duration_s"])
        duration = max(candidates)
    duration = float(duration)
    if duration <= 0:
        raise ValueError("motion_craft: duration_s must be positive")
    return {"kind": "scene", "fps": fps, "duration_s": _round(duration),
            "sections": sections}


def motion_craft_check(plan):
    """افحص خطة حركة كاملة؛ الأخطاء تمنع التسليم."""
    findings = []
    for kind, section in plan["sections"].items():
        check = _SECTION_CHECKERS[kind](section)
        for f in check["findings"]:
            item = dict(f)
            item["section"] = kind
            findings.append(item)
    errors = sum(1 for f in findings if f["severity"] == "error")
    return {"ok": errors == 0, "errors": errors,
            "warnings": len(findings) - errors, "findings": findings,
            "sections": sorted(plan["sections"])}


def motion_craft_frame(plan, t):
    """حوّل الخطة كلها إلى قيم في اللحظة t (حتمي)."""
    t = float(t)
    out = {"t": _round(t)}
    sections = plan["sections"]
    if "arc" in sections:
        out["arc"] = sections["arc"]["points"]
    if "parallax" in sections:
        camera_x = sections["parallax"]["camera_speed_px_s"] * t
        out["parallax"] = parallax_frame(sections["parallax"], camera_x)
    if "cel" in sections:
        out["cel"] = cel_loop_frame(
            sections["cel"], int(t * plan["fps"]))
    if "gesture" in sections:
        gesture = sections["gesture"]
        out["gesture"] = {
            "legible": gesture.get("silhouette", {}).get("legible"),
            "flow_smooth": gesture.get("flow", {}).get("smooth"),
            "curve": gesture.get("flow", {}).get("curve"),
        }
    if "squash" in sections:
        out["squash"] = squash_stretch_frame(sections["squash"], t)
    return out


def motion_craft_report(plan):
    """تقرير كامل: فحص + نص."""
    check = motion_craft_check(plan)
    result = {"capability": "motion.craft",
              "duration_s": plan["duration_s"],
              "fps": plan["fps"],
              "sections": check["sections"],
              "errors": check["errors"],
              "warnings": check["warnings"],
              "findings": check["findings"],
              "ok": check["ok"]}
    result["text"] = motion_craft_text(plan)
    return result


def motion_craft_text(plan):
    """سطر ملخص + سطر لكل ملاحظة."""
    check = motion_craft_check(plan)
    lines = ["حرفة حركة: أقسام %s، %d خطأ — %s"
             % (", ".join(check["sections"]), check["errors"],
                "تُسلَّم" if check["ok"] else "ممنوعة التسليم")]
    for f in check["findings"]:
        lines.append("[%s/%s] %s" % (f["section"], f["code"],
                                     f["message"]))
    if check["ok"]:
        lines.append("كل الأقسام تُغلق وتُقرأ: القوس على دائرته، "
                     "والطبقات بلا قفزة، والخلايا تعيد نفسها، "
                     "والصورة الظلية مقروءة، والمساحة محفوظة.")
    return "\n".join(lines)


# ---------------------------------------------------------- ربط السجل

def _motion_craft_handler(payload):
    if not isinstance(payload, dict):
        raise ValueError("motion_craft needs a dict payload")
    if "kind" in payload or "track" in payload:
        kind = str(payload.get("kind") or "scene").strip().lower()
        if kind not in KINDS:
            raise ValueError(
                "motion_craft: kind %r -- write one of %s"
                % (kind, list(KINDS)))
        track = payload.get("track")
        if not isinstance(track, dict):
            raise ValueError("motion_craft: track must be a dict")
        spec = {"scene": track}.get(kind, {kind: track})
        if kind == "scene":
            spec = dict(track)
        return motion_craft_report(motion_craft_plan(spec))
    spec = payload.get("spec", payload)
    return motion_craft_report(motion_craft_plan(spec))


HANDLERS = {"motion.craft": _motion_craft_handler}
INFO = {
    "motion.craft": ("اصنع حركة: قوس وparallax وحلقات وإيماءة "
                     "وضغط/تمدد", "track, kind"),
}
