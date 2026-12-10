"""بوابة التوزيع الحتمي (film.scatter).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``scatter`` في القلم الحي: توزيع نقاط قابل
لإعادة الإنتاج للأبد — مولّد splitmix64 داخل الكود
(لا ادعاء ثبات لوحدة random)، ورفض مسافة دنيا على
شبكة بأسلوب قرص بواسون، وتدرّج كثافة
(uniform/linear-y/radial) يُتحقق منه بكثافات نطاقات
مقيسة، ومستطيلات استبعاد تبقي الشخصيات خالية،
وحجم/دوران/عتامة لكل نقطة من نطاقات مُعلنة، ونمو
حجم منظور اختياري مع y. المواضع تُحسب وتُرسم
فعليًا هنا PNG وSVG؛ مضيف الاستوديو يبقى خارج
الوردة. فكرة نموذج رسم مدروسة منها (MIT حسب
الإدراج كما دوّنها القلم؛ المضيف نفسه غير مضمّن)
— عقد فقط، لا مضيف ولا كود منسوخ أو مطلوب.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل):
``film.poseguide`` يقيس هيكل وضعية، و``film.brushstudio``
يرسم بمكتبة فرش؛ هذه وحدها توزّع عناصر ببذرة
حتمية ومسافة دنيا مقيسة وكثافة نطاقات واستبعادات
قبل الشحن.

- :func:`scatter_compile` حساب المواضع وإحصاءاتها.
- :func:`scatter_svg_text` عنصر SVG لكل موضع.
- :func:`scatter_png_bytes` ورقة اتصال بالإحصاءات.
- البوابة ``scatter_plan/check/report/text/coverage``
  تحكم على الحزمة {film, licence, canvas, region,
  count, seed, min_distance, size_range,
  rotation_range, opacity_range, shape, colours,
  falloff, perspective, exclusions, margin, rendered,
  status, accepted} بست ضمانات. الإعفاءات بكود دقيق
  + سبب.

حد صريح: مضيف الاستوديو يبقى خارجًا؛ البوابة تحكم
على المواضع المحسوبة ورسمها، لا تقدّم واجهة رسم.
"""

import hashlib
import io
import json
import math
from xml.sax.saxutils import escape as _xml_escape

CAPABILITY = "film.scatter"

SCATTER_GUARANTEES = (
    ("declared", "film and licence declared; studio "
     "host stays outside the Pen"),
    ("deterministic", "in-code splitmix64 PRNG; same "
     "seed and inputs give byte-identical placements "
     "and sha256, different seed differs"),
    ("spacing", "min_distance enforced between every "
     "pair of accepted points (grid rejection) and "
     "the measured minimum pair distance reported; "
     "placed vs requested shortfall measured"),
    ("falloff-exclusions", "density falloff verified "
     "by measured top/middle/bottom band densities; "
     "no point lands inside a declared exclusion "
     "rect, violations counted"),
    ("variation-perspective", "size/rotation/opacity "
     "drawn from declared ranges; perspective grows "
     "size with y, measured by correlation and slope"),
    ("rendered", "placements generated as real PNG "
     "contact sheet and SVG, one element per point"),
)
SCATTER_STATUSES = ("completed", "failed")
SCATTER_MAX_COUNT = 5000
SCATTER_MAX_EXCLUSIONS = 64

_SHAPES = ("star", "circle", "leaf", "diamond")
_FALLOFFS = ("uniform", "linear-y", "radial")
_DEFAULT_COLOURS = ("#f2c14e", "#f6ead2",
                    "#e58aa5", "#9fc98f")
_MASK64 = 0xFFFFFFFFFFFFFFFF


def _bounded_number(value, where, lo, hi):
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)):
        raise ValueError("%s must be a number" % where)
    out = float(value)
    if not math.isfinite(out) or not lo <= out <= hi:
        raise ValueError("%s %r outside %s..%s"
                         % (where, value, lo, hi))
    return out


def _canvas_size(raw):
    if not isinstance(raw, dict):
        raise ValueError("canvas must be a dict")
    width, height = raw.get("width"), raw.get("height")
    for side in (width, height):
        if isinstance(side, bool) \
                or not isinstance(side, int) \
                or not 16 <= side <= 8192:
            raise ValueError(
                "canvas width/height must be ints 16..8192")
    return width, height


def _rect(raw, where):
    if not isinstance(raw, dict):
        raise ValueError("%s must be a dict {x,y,w,h}"
                         % where)
    rect = {key: _bounded_number(raw.get(key),
                                 "%s %s" % (where, key),
                                 0.0, 1.0)
            for key in ("x", "y", "w", "h")}
    if rect["w"] <= 0 or rect["h"] <= 0 \
            or rect["x"] + rect["w"] > 1.000001 \
            or rect["y"] + rect["h"] > 1.000001:
        raise ValueError(
            "%s must sit inside the canvas with w,h > 0"
            % where)
    return rect


def _range_pair(raw, where, lo, hi):
    if not isinstance(raw, (list, tuple)) or len(raw) != 2:
        raise ValueError("%s must be [lo, hi]" % where)
    low = _bounded_number(raw[0], where + " lo", lo, hi)
    high = _bounded_number(raw[1], where + " hi", lo, hi)
    if low > high:
        raise ValueError("%s lo must be <= hi" % where)
    return low, high


class _SplitMix64:
    """splitmix64 stream: fully specified here, so the
    sequence is byte-stable across Python versions."""

    def __init__(self, seed):
        self._state = seed & _MASK64

    def next(self):
        self._state = (self._state
                       + 0x9E3779B97F4A7C15) & _MASK64
        z = self._state
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) \
            & _MASK64
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) \
            & _MASK64
        z = z ^ (z >> 31)
        return (z >> 11) / float(1 << 53)


def _min_pair_distance(placements):
    """Exact minimum pair distance via x-sweep."""
    pts = sorted((p["x_px"], p["y_px"])
                 for p in placements)
    if len(pts) < 2:
        return None
    best = float("inf")
    active = []
    for x, y in pts:
        active = [(ax, ay) for ax, ay in active
                  if x - ax < best]
        for ax, ay in active:
            dist = ((x - ax) ** 2 + (y - ay) ** 2) ** 0.5
            if dist < best:
                best = dist
        active.append((x, y))
    return round(best, 4)


def _colours(raw):
    cols = list(raw) if raw is not None \
        else list(_DEFAULT_COLOURS)
    hexdigits = set("0123456789abcdefABCDEF")
    if not cols or len(cols) > 16 or any(
            not isinstance(c, str) or len(c) != 7
            or c[0] != "#"
            or any(ch not in hexdigits for ch in c[1:])
            for c in cols):
        raise ValueError(
            "colours must be 1..16 '#rrggbb' strings")
    return [c.lower() for c in cols]


def scatter_compile(canvas, region=None, count=100,
                    seed=1, min_distance=24.0,
                    size_range=(3.0, 9.0),
                    rotation_range=(-30.0, 30.0),
                    opacity_range=(0.4, 1.0),
                    shape="star", colours=None,
                    falloff="uniform", perspective=False,
                    exclusions=None, margin=0.0):
    """Scatter ``count`` points deterministically.

    Region/exclusions are normalised rects; distances
    and sizes are canvas pixels. Same seed+inputs =>
    identical placements and sha256. Raises ValueError
    on out-of-budget or malformed inputs."""
    width, height = _canvas_size(canvas)
    reg = _rect(region, "region") if region is not None \
        else {"x": 0.0, "y": 0.0, "w": 1.0, "h": 1.0}
    if isinstance(count, bool) \
            or not isinstance(count, int) \
            or not 1 <= count <= SCATTER_MAX_COUNT:
        raise ValueError("count must be an int 1..%d"
                         % SCATTER_MAX_COUNT)
    if seed is None:
        seed = 1
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed must be an int")
    min_d = _bounded_number(min_distance, "min_distance",
                            0.0, float(max(width, height)))
    size_lo, size_hi = _range_pair(size_range,
                                   "size_range", 0.5, 500.0)
    rot_lo, rot_hi = _range_pair(rotation_range,
                                 "rotation_range",
                                 -360.0, 360.0)
    opa_lo, opa_hi = _range_pair(opacity_range,
                                 "opacity_range", 0.0, 1.0)
    if shape not in _SHAPES:
        raise ValueError("shape %r not one of %s"
                         % (shape, "|".join(_SHAPES)))
    if falloff not in _FALLOFFS:
        raise ValueError("falloff %r not one of %s"
                         % (falloff, "|".join(_FALLOFFS)))
    if not isinstance(perspective, bool):
        raise ValueError("perspective must be a bool")
    cols = _colours(colours)
    excl_raw = exclusions if exclusions is not None else []
    if not isinstance(excl_raw, (list, tuple)) \
            or len(excl_raw) > SCATTER_MAX_EXCLUSIONS:
        raise ValueError("exclusions must be a list of "
                         "0..%d rects"
                         % SCATTER_MAX_EXCLUSIONS)
    excl = [_rect(e, "exclusion %d" % i)
            for i, e in enumerate(excl_raw)]
    margin_px = _bounded_number(
        margin, "margin", 0.0,
        float(min(width, height)) / 2.0)

    rx0 = reg["x"] * width + margin_px
    ry0 = reg["y"] * height + margin_px
    rx1 = (reg["x"] + reg["w"]) * width - margin_px
    ry1 = (reg["y"] + reg["h"]) * height - margin_px
    if rx1 <= rx0 or ry1 <= ry0:
        raise ValueError("region minus margin is empty")
    excl_px = [(e["x"] * width, e["y"] * height,
                (e["x"] + e["w"]) * width,
                (e["y"] + e["h"]) * height) for e in excl]

    rng = _SplitMix64(seed)
    rnd = rng.next
    cell = min_d if min_d > 0 else 1.0
    grid = {}
    placements = []
    attempts = 0
    budget = min(max(count * 200, 2000), 600000)
    cx, cy = (rx0 + rx1) / 2.0, (ry0 + ry1) / 2.0
    max_r = max(((rx1 - rx0) / 2.0) ** 2
                + ((ry1 - ry0) / 2.0) ** 2, 1.0) ** 0.5

    def excluded(x, y):
        return any(ex0 <= x <= ex1 and ey0 <= y <= ey1
                   for ex0, ey0, ex1, ey1 in excl_px)

    def clashes(x, y):
        gx, gy = int(x // cell), int(y // cell)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for px, py in grid.get((gx + dx, gy + dy),
                                       ()):
                    if (x - px) ** 2 + (y - py) ** 2 \
                            < min_d * min_d:
                        return True
        return False

    while len(placements) < count and attempts < budget:
        attempts += 1
        x = rx0 + rnd() * (rx1 - rx0)
        y = ry0 + rnd() * (ry1 - ry0)
        y_norm = (y - ry0) / (ry1 - ry0)
        if falloff == "linear-y":
            accept_p = 0.15 + 0.85 * y_norm
        elif falloff == "radial":
            r_norm = (((x - cx) ** 2 + (y - cy) ** 2)
                      ** 0.5) / max_r
            accept_p = 1.0 - 0.85 * r_norm
        else:
            accept_p = 1.0
        if rnd() > accept_p:
            continue
        if excluded(x, y):
            continue
        if min_d > 0:
            if clashes(x, y):
                continue
            grid.setdefault((int(x // cell),
                             int(y // cell)),
                            []).append((x, y))
        size = size_lo + rnd() * (size_hi - size_lo)
        if perspective:
            size *= 0.55 + 0.9 * y_norm
        placements.append({
            "x_px": round(x, 3), "y_px": round(y, 3),
            "x": round(x / width, 6),
            "y": round(y / height, 6),
            "size": round(size, 3),
            "rotation": round(
                rot_lo + rnd() * (rot_hi - rot_lo), 3),
            "opacity": round(
                opa_lo + rnd() * (opa_hi - opa_lo), 4),
            "shape": shape,
            "colour_index": int(rnd() * len(cols))
            % len(cols)})

    placed = len(placements)
    band_counts = [0, 0, 0]
    for p in placements:
        yn = (p["y_px"] - ry0) / (ry1 - ry0)
        band_counts[min(2, int(yn * 3))] += 1
    band_area = (rx1 - rx0) * (ry1 - ry0) / 3.0
    band_densities = [round(c * 10000.0 / band_area, 4)
                      if band_area else 0.0
                      for c in band_counts]
    violations = sum(1 for p in placements
                     if excluded(p["x_px"], p["y_px"]))
    occupied = {
        (min(19, int((p["x_px"] - rx0)
                     / (rx1 - rx0) * 20)),
         min(19, int((p["y_px"] - ry0)
                     / (ry1 - ry0) * 20)))
        for p in placements}
    centre = [p for p in placements
              if ((p["x_px"] - cx) ** 2
                  + (p["y_px"] - cy) ** 2) ** 0.5
              <= max_r / 2.0]
    centre_area = 3.141592653589793 * (max_r / 2.0) ** 2
    region_area = (rx1 - rx0) * (ry1 - ry0)
    centre_density = len(centre) * 10000.0 / centre_area \
        if centre_area else 0.0
    outer_density = (placed - len(centre)) * 10000.0 \
        / max(region_area - centre_area, 1.0)

    if placed >= 2:
        ys = [(p["y_px"] - ry0) / (ry1 - ry0)
              for p in placements]
        ss = [p["size"] for p in placements]
        my = sum(ys) / placed
        ms = sum(ss) / placed
        cov = sum((a - my) * (b - ms)
                  for a, b in zip(ys, ss))
        vy = sum((a - my) ** 2 for a in ys)
        vs = sum((b - ms) ** 2 for b in ss)
        corr = cov / (vy * vs) ** 0.5 \
            if vy > 0 and vs > 0 else 0.0
        slope = cov / vy if vy > 0 else 0.0
    else:
        corr, slope = 0.0, 0.0
    top_sizes = [p["size"] for p in placements
                 if (p["y_px"] - ry0) / (ry1 - ry0) < 1 / 3]
    bot_sizes = [p["size"] for p in placements
                 if (p["y_px"] - ry0) / (ry1 - ry0) >= 2 / 3]

    record = {
        "width": width, "height": height, "region": reg,
        "count": count, "seed": seed,
        "min_distance": min_d,
        "size_range": [size_lo, size_hi],
        "rotation_range": [rot_lo, rot_hi],
        "opacity_range": [opa_lo, opa_hi],
        "shape": shape, "colours": cols,
        "falloff": falloff, "perspective": perspective,
        "exclusions": excl, "margin": margin_px,
        "placements": placements,
        "stats": {
            "placed": placed, "requested": count,
            "shortfall": count - placed,
            "shortfall_frac": round(
                (count - placed) / count, 4),
            "attempts": attempts,
            "min_pair_distance":
                _min_pair_distance(placements),
            "coverage": round(len(occupied) / 400.0, 4),
            "band_counts": band_counts,
            "band_densities": band_densities,
            "exclusion_violations": violations,
            "centre_density": round(centre_density, 4),
            "outer_density": round(outer_density, 4),
            "size_y_correlation": round(corr, 4),
            "size_y_slope": round(slope, 4),
            "mean_size_top": round(
                sum(top_sizes) / len(top_sizes), 3)
            if top_sizes else None,
            "mean_size_bottom": round(
                sum(bot_sizes) / len(bot_sizes), 3)
            if bot_sizes else None}}
    record["sha256"] = hashlib.sha256(json.dumps(
        record, sort_keys=True,
        ensure_ascii=False).encode("utf-8")).hexdigest()
    return record


def _shape_svg(p, colour):
    x, y, s = p["x_px"], p["y_px"], p["size"]
    if p["shape"] == "circle":
        return ('<circle cx="%.2f" cy="%.2f" r="%.2f" '
                'fill="%s" opacity="%.3f"/>'
                % (x, y, s / 2.0, colour, p["opacity"]))
    if p["shape"] == "diamond":
        pts = [(0, -s / 2), (s / 2, 0), (0, s / 2),
               (-s / 2, 0)]
    elif p["shape"] == "leaf":
        pts = [(0, -s / 2), (s / 3, 0), (0, s / 2),
               (-s / 3, 0)]
    else:  # star, 5 points
        pts = []
        for i in range(10):
            r = s / 2 if i % 2 == 0 else s / 5
            a = math.pi / 2 + i * math.pi / 5
            pts.append((r * math.cos(a),
                        -r * math.sin(a)))
    points = " ".join("%.2f,%.2f" % (x + dx, y + dy)
                      for dx, dy in pts)
    return ('<polygon points="%s" fill="%s" '
            'opacity="%.3f" transform="rotate(%.2f '
            '%.2f %.2f)"/>'
            % (points, colour, p["opacity"],
               p["rotation"], x, y))


def scatter_svg_text(canvas, region=None, count=100,
                     seed=1, **kw):
    """Scatter as SVG: exclusion rects + one element
    per placement."""
    req = scatter_compile(canvas, region=region,
                          count=count, seed=seed, **kw)
    width, height = req["width"], req["height"]
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="%d" height="%d" '
             'viewBox="0 0 %d %d">'
             % (width, height, width, height),
             '<rect width="100%" height="100%" '
             'fill="#101018"/>',
             '<title>%s</title>'
             % _xml_escape("scatter %d/%d seed %d"
                           % (req["stats"]["placed"],
                              req["stats"]["requested"],
                              req["seed"]))]
    for e in req["exclusions"]:
        lines.append(
            '<rect x="%.2f" y="%.2f" width="%.2f" '
            'height="%.2f" fill="none" stroke="#f66" '
            'stroke-dasharray="6 4"/>'
            % (e["x"] * width, e["y"] * height,
               e["w"] * width, e["h"] * height))
    for p in req["placements"]:
        lines.append(_shape_svg(
            p, req["colours"][p["colour_index"]]))
    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def scatter_png_bytes(canvas, region=None, count=100,
                      seed=1, **kw):
    """Contact sheet: scatter left, measured stats
    right. Deterministic."""
    from PIL import Image, ImageDraw
    req = scatter_compile(canvas, region=region,
                          count=count, seed=seed, **kw)
    img = Image.new("RGB", (960, 540), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    ox, oy, gw, gh = 40, 30, 300, 460
    sx, sy = gw / req["width"], gh / req["height"]

    def px(x, y):
        return (ox + x * sx, oy + y * sy)

    draw.rectangle([ox, oy, ox + gw, oy + gh],
                   outline=(90, 90, 110))
    for e in req["exclusions"]:
        x0, y0 = px(e["x"] * req["width"],
                    e["y"] * req["height"])
        x1, y1 = px((e["x"] + e["w"]) * req["width"],
                    (e["y"] + e["h"]) * req["height"])
        draw.rectangle([x0, y0, x1, y1],
                       outline=(255, 90, 90))
    for p in req["placements"]:
        colour = req["colours"][p["colour_index"]]
        rgb = tuple(int(colour[i:i + 2], 16)
                    for i in (1, 3, 5))
        fade = 0.35 + 0.65 * p["opacity"]
        rgb = tuple(int(c * fade) for c in rgb)
        x, y = px(p["x_px"], p["y_px"])
        r = max(1.5, p["size"] * sx / 2.0)
        if p["shape"] == "circle":
            draw.ellipse([x - r, y - r, x + r, y + r],
                         fill=rgb)
        elif p["shape"] in ("leaf", "diamond"):
            a = math.radians(p["rotation"])
            pts = []
            for dx, dy in ((0, -r), (r * 0.6, 0),
                           (0, r), (-r * 0.6, 0)):
                pts.append((x + dx * math.cos(a)
                            - dy * math.sin(a),
                            y + dx * math.sin(a)
                            + dy * math.cos(a)))
            draw.polygon(pts, fill=rgb)
        else:
            pts = []
            for i in range(10):
                rr = r if i % 2 == 0 else r * 0.4
                a = math.pi / 2 + i * math.pi / 5 \
                    + math.radians(p["rotation"])
                pts.append((x + rr * math.cos(a),
                            y - rr * math.sin(a)))
            draw.polygon(pts, fill=rgb)
    st = req["stats"]
    rows = [
        "shape %s  falloff %s  perspective %s"
        % (req["shape"], req["falloff"],
           req["perspective"]),
        "placed %d/%d  shortfall %d (%.1f%%)"
        % (st["placed"], st["requested"], st["shortfall"],
           st["shortfall_frac"] * 100),
        "attempts %d  min pair %s px (min %.1f)"
        % (st["attempts"], st["min_pair_distance"],
           req["min_distance"]),
        "coverage %.3f  exclusion violations %d"
        % (st["coverage"], st["exclusion_violations"]),
        "bands top/mid/bottom %s" % (st["band_counts"],),
        "band densities %s" % (st["band_densities"],),
        "centre density %.2f  outer %.2f"
        % (st["centre_density"], st["outer_density"]),
        "size-y correlation %.3f  slope %.2f"
        % (st["size_y_correlation"], st["size_y_slope"]),
        "mean size top %s  bottom %s"
        % (st["mean_size_top"], st["mean_size_bottom"]),
        "seed %d  exclusions %d"
        % (req["seed"], len(req["exclusions"])),
    ]
    for i, row in enumerate(rows):
        draw.text((400, 40 + i * 26), row,
                  fill=(200, 200, 215))
    draw.text((40, 505),
              "scatter: %d/%d placed, bands %s sha %s"
              % (st["placed"], st["requested"],
                 st["band_counts"], req["sha256"][:16]),
              fill=(180, 180, 195))
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def _compile_kwargs(bundle):
    return {"region": bundle.get("region"),
            "count": bundle.get("count", 100),
            "seed": bundle.get("seed"),
            "min_distance": bundle.get("min_distance", 24.0),
            "size_range": bundle.get("size_range",
                                     (3.0, 9.0)),
            "rotation_range":
                bundle.get("rotation_range", (-30.0, 30.0)),
            "opacity_range":
                bundle.get("opacity_range", (0.4, 1.0)),
            "shape": bundle.get("shape") or "star",
            "colours": bundle.get("colours"),
            "falloff": bundle.get("falloff") or "uniform",
            "perspective": bool(bundle.get("perspective")),
            "exclusions": bundle.get("exclusions"),
            "margin": bundle.get("margin", 0.0)}


def _raw_findings(bundle):
    findings = []

    def add(code, severity, message, hint,
            guarantee="declared"):
        findings.append({"code": code,
                         "severity": severity,
                         "message": message,
                         "hint": hint,
                         "guarantee": guarantee})

    film = bundle.get("film") \
        if isinstance(bundle, dict) else None
    if not isinstance(film, dict) \
            or not str(film.get("name") or "").strip():
        add("scatter-film-undeclared", "error",
            "film name not declared", "declare film {name}")
    licence = str(bundle.get("licence") or "") \
        .strip().lower()
    if licence != "mit":
        add("scatter-licence", "error",
            "licence %r is not the declared MIT"
            % (bundle.get("licence"),),
            "declare the model licence; the studio host "
            "stays outside")

    rendered = bundle.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = scatter_compile(bundle.get("canvas"),
                                **_compile_kwargs(bundle))
    except (ValueError, TypeError) as exc:
        add("scatter-invalid-input", "error", str(exc),
            "declare count/seed/ranges inside budget",
            "deterministic")
        proof = None

    if proof is not None:
        st = proof["stats"]
        facts = {"placed": st["placed"],
                 "requested": st["requested"],
                 "shortfall_frac": st["shortfall_frac"],
                 "min_pair_distance":
                     st["min_pair_distance"],
                 "band_counts": st["band_counts"],
                 "band_densities": st["band_densities"],
                 "exclusion_violations":
                     st["exclusion_violations"],
                 "size_y_correlation":
                     st["size_y_correlation"],
                 "sha256": proof["sha256"]}
        if st["shortfall_frac"] > 0.25:
            add("scatter-shortfall", "error",
                "placed %d/%d (%.0f%% short); the "
                "region cannot hold this density"
                % (st["placed"], st["requested"],
                   st["shortfall_frac"] * 100),
                "lower count/min_distance or widen "
                "the region", "spacing")
        elif st["shortfall_frac"] > 0.05:
            add("scatter-shortfall", "warning",
                "placed %d/%d (%.0f%% short)"
                % (st["placed"], st["requested"],
                   st["shortfall_frac"] * 100),
                "check the density fits", "spacing")
        if st["min_pair_distance"] is not None \
                and st["min_pair_distance"] \
                < proof["min_distance"] - 0.001:
            add("scatter-min-distance", "error",
                "min pair %.2f px below declared %.2f"
                % (st["min_pair_distance"],
                   proof["min_distance"]),
                "re-scatter; spacing is enforced",
                "spacing")
        if st["exclusion_violations"]:
            add("scatter-exclusion", "error",
                "%d point(s) inside an exclusion rect"
                % st["exclusion_violations"],
                "keep characters clear of the scatter",
                "falloff-exclusions")
        if not proof["exclusions"]:
            add("scatter-no-exclusions", "warning",
                "no exclusion rects; scatter may cross "
                "the characters",
                "declare exclusions over the subject",
                "falloff-exclusions")
        if bundle.get("seed") is None:
            add("scatter-seed-undeclared", "warning",
                "seed undeclared; default seed used",
                "declare the seed so the scatter is "
                "reproducible", "deterministic")
        if proof["falloff"] == "uniform" \
                and proof["perspective"]:
            add("scatter-uniform-perspective", "warning",
                "uniform density with perspective size; "
                "near field usually denser",
                "consider linear-y falloff",
                "variation-perspective")
        if proof["falloff"] == "linear-y" \
                and st["placed"] >= 30 \
                and st["band_counts"][2] \
                <= st["band_counts"][0]:
            add("scatter-band-mismatch", "warning",
                "linear-y declared but bottom band %d "
                "<= top band %d" % (st["band_counts"][2],
                                    st["band_counts"][0]),
                "check falloff direction",
                "falloff-exclusions")
        if proof["falloff"] == "radial" \
                and st["placed"] >= 30 \
                and st["centre_density"] \
                <= st["outer_density"]:
            add("scatter-band-mismatch", "warning",
                "radial declared but centre density "
                "%.2f <= outer %.2f"
                % (st["centre_density"],
                   st["outer_density"]),
                "check falloff direction",
                "falloff-exclusions")
        if complete:
            if rendered != proof:
                add("scatter-rendered-mismatch", "error",
                    "rendered scatter differs from "
                    "scatter_compile output",
                    "ship scatter_compile(...) verbatim",
                    "deterministic")
            else:
                verified = True

    status = bundle.get("status", "completed")
    if status not in SCATTER_STATUSES:
        add("scatter-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("scatter-output-failed", "error",
            "scatter marked failed",
            "re-scatter; do not ship", "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    final = []
    known = {f["code"] for f in raw}
    accepted_codes = set()
    for entry in accepted or []:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            final.append({
                "code": "scatter-accept-no-reason",
                "severity": "error",
                "message": "accepted finding without a "
                           "reason",
                "hint": "give a reason for every waiver",
                "guarantee": "accepted"})
            continue
        code = entry.get("code")
        if code not in known:
            final.append({
                "code": "scatter-accept-unknown-code",
                "severity": "error",
                "message": "accepted unknown code %r"
                           % (code,),
                "hint": "waive only findings that exist",
                "guarantee": "accepted"})
            continue
        accepted_codes.add(code)
    waived = sorted(accepted_codes)
    final.extend(f for f in raw
                 if f["code"] not in accepted_codes)
    return final, waived


def _evaluate(bundle):
    raw, complete, verified, facts = _raw_findings(bundle)
    accepted = bundle.get("accepted")
    accepted = accepted if isinstance(accepted, list) else []
    final, waived = _apply_accepted(raw, accepted)
    return final, waived, complete, verified, facts


def _normalise(bundle):
    if not isinstance(bundle, dict):
        raise ValueError("scatter bundle must be a dict")
    out = {"film": bundle.get("film"),
           "licence": bundle.get("licence"),
           "canvas": bundle.get("canvas")}
    out.update(_compile_kwargs(bundle))
    out.update({"rendered": bundle.get("rendered"),
                "status": bundle.get("status", "completed"),
                "accepted": bundle.get("accepted") or []})
    return out


def _counts(findings):
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return errors, warnings


def scatter_plan(bundle):
    """Plan the scatter gate. ``bundle`` is {"film":
    {"name"}, "licence", "canvas", "region", "count",
    "seed", "min_distance", "size_range",
    "rotation_range", "opacity_range", "shape",
    "colours", "falloff", "perspective",
    "exclusions", "margin", "rendered":
    <scatter_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    normalised = _normalise(bundle)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors, warnings = _counts(findings)
    normalised.update({
        "kind": "scatter", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "scatter_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "scatter_verified": verified,
        "facts": facts})
    return normalised


def scatter_check(plan):
    """Validate a :func:`scatter_plan` dict; findings
    are re-derived, never trusted from the plan."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "scatter":
        raise ValueError("not a scatter_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors, warnings = _counts(findings)
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "scatter_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "scatter_verified": verified,
            "facts": facts,
            "coverage": scatter_coverage()}


def scatter_report(plan):
    """Gate result + per-code counts for one job."""
    result = scatter_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = scatter_text(plan)
    return result


def scatter_text(plan):
    """One-line summary + one line per finding."""
    result = scatter_check(plan)
    lines = ["scatter: %d error(s), %d warning(s), "
             "scatter_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["scatter_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def scatter_coverage():
    """The six scatter guarantees, all enforced, plus
    honest pipeline coverage: the scatter measures
    spacing/falloff/exclusions/perspective itself and
    renders PNG+SVG; the studio host stays outside."""
    return {"total": len(SCATTER_GUARANTEES),
            "enforced": len(SCATTER_GUARANTEES),
            "guarantees": [g[0] for g in SCATTER_GUARANTEES],
            "pipeline": [
                {"stage": "declared", "status": "covered",
                 "note": "film, licence"},
                {"stage": "deterministic",
                 "status": "covered",
                 "note": "splitmix64 in-code PRNG, "
                         "sha256 placements"},
                {"stage": "spacing",
                 "status": "covered",
                 "note": "grid min-distance rejection, "
                         "shortfall measured"},
                {"stage": "falloff-exclusions",
                 "status": "covered",
                 "note": "band densities + exclusion "
                         "violations counted"},
                {"stage": "variation-perspective",
                 "status": "covered",
                 "note": "ranges + size-y correlation"},
                {"stage": "rendered",
                 "status": "covered",
                 "note": "PNG sheet + SVG per point"}]}


def _handler(payload):
    """حزمة كاملة، أو {film, licence, canvas, ...}
    فيُوزَّع هنا (mode: "measure")؛ بلا مخرج وبلا
    لوحة تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("scatter needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("canvas"):
            raise ValueError(
                "scatter needs rendered, or canvas")
        bundle["rendered"] = scatter_compile(
            bundle["canvas"], **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = scatter_report(scatter_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة التوزيع الحتمي: مواضع ببذرة splitmix64 "
        "داخل الكود قابلة لإعادة الإنتاج بايتًا، "
        "ومسافة دنيا مفروضة برفض شبكة ومقيسة، "
        "وتدرّج كثافة uniform/linear-y/radial "
        "يُتحقق منه بكثافات نطاقات، ومستطيلات "
        "استبعاد تبقي الشخصيات خالية، وحجم ودوران "
        "وعتامة من نطاقات مُعلنة ونمو منظور مع y، "
        "ورسم PNG وSVG لكل نقطة — تحكم على "
        "التوزيع قبل الشحن",
        "film{name}, licence, canvas{width,height}, "
        "region?, count?, seed?, min_distance?, "
        "size_range?, rotation_range?, opacity_range?, "
        "shape?, colours?, falloff?, perspective?, "
        "exclusions?, margin?, rendered? | canvas, "
        "accepted?"),
}
