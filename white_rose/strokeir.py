"""بوابة التمثيل الوسيط لضربات القلم المؤقّتة (film.strokeir).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة فكرة
``stroke-IR`` في القلم الحي (هبطت على main بعد ``fb989f0``
حتى ``1a5a392``): ضربات قلم مؤقّتة كتمثيل وسيط من الدرجة
الأولى — الضربة جريان قلم منزّل من نقاط {x, y, t, pressure?,
pen_down?} (أو صفوف (x, y[, t[, pressure]])). التجميع
يتحقق منها وينظّمها: تنعيم سافيتزكي-غولاي بطرفين محفوظين،
تسوية خط قاعدة اختيارية، عرض قلم لكل نقطة من ضغط حقيقي
إن وُجد وإلا مشتق من السرعة (والوضع معلن أبدًا مخفي)،
مضلع شريط مملوء لكل ضربة، طول قوس ومدة وصندوق إحاطة،
وSVG متحرك بتوقيت stroke-dashoffset، وهاش sha256 للتمثيل
القانوني. مصدر الترخيص جزء من الحزمة: source={engine,
licence, weights_licence}؛ الأوزان المجهولة/غير المرخّصة
تُعلَّم وتُحجب بالبوابة (نموذج longhand المدروس فقط؛
محرك الخطاط وأوزانه DO-NOT-EMBED، لا كود منسوخ).

الفرق عن القدرات القريبة: ``visual.stroke_schedule`` يرتب
ظهور ضربات جاهزة، و``render.stroke_png`` يرسم ضربات مبسطة
صورة، و``film.penfill`` حشو تهشير، وgates_morph/glyphmorph
تحويل أشكال/كلمات. هذه تجمّع إدخال قلم مؤقّت ملتقطًا أو
مؤلَّفًا إلى تمثيل وسيط قابل للرندر ومؤقّت وتحكم عليه.

- :func:`stroke_ir_compile` تجميع الضربات إلى التمثيل
  وحقائقه المقيسة وهاش الإثبات.
- :func:`stroke_ir_png_bytes` صورة PNG لأشرطة الضربات.
- البوابة ``strokeir_plan/check/report/text/coverage``
  تحكم على الحزمة {film, source, strokes, params,
  rendered, status, accepted} بست ضمانات: إعلان، ضربات،
  توقيت، عرض، ترخيص، ومخرج معاد اشتقاقه بهاش مثبّت.
  الإعفاءات ``accepted`` بكود دقيق + سبب مكتوب؛ التحذير
  وحده يسحب ``strokeir_verified`` وبالتالي الجاهزية،
  حتى لو أُعفي.

حد صريح: أن تُقرأ الضربات خط يد جميلًا يبقى حكمًا بشريًا،
ولا يُدّعى أي تعرّف على الخط؛ البوابة تثبت أن التمثيل
المشحون هو المعاد اشتقاقه وأن مصدره مرخّص معلوم.
"""

import hashlib
import io
import json
import math

CAPABILITY = "film.strokeir"

STROKEIR_GUARANTEES = (
    ("declared", "film and stroke source declared"),
    ("strokes", ">=2 strokes, >=8 points, valid points"),
    ("timing", "time non-decreasing, duration measured"),
    ("width", "width mode declared: pressure or speed"),
    ("licence", "engine + weights licence provenance known"),
    ("output", "IR re-derived, sha pinned, done"),
)
STROKEIR_STATUSES = ("completed", "failed")
STROKEIR_MIN_STROKES = 2
STROKEIR_MIN_POINTS = 8
STROKEIR_MAX_STROKES = 64
STROKEIR_MAX_POINTS = 4096
STROKEIR_FAST_WARN = 2500.0
STROKEIR_BBOX_WARN = 4000.0
STROKEIR_MANY_POINTS_WARN = 1500

_OK_LICENCES = (
    "mit", "apache-2.0", "apache 2.0", "bsd", "bsd-2-clause",
    "bsd-3-clause", "isc", "ofl", "sil ofl", "cc0",
    "public domain", "own", "own code", "living pen",
    "none-used", "no-weights")

# سرعة خط الكتابة اليدوية لتركيب زمن مفقود من طول القوس.
_SYNTH_SPEED = 260.0
# فجوة صمت بين ضربة وأخرى عند تركيب الزمن.
_STROKE_GAP = 0.12


def _num(value, what):
    if isinstance(value, bool) or value is None:
        raise ValueError("%s must be a number" % what)
    try:
        out = float(value)
    except (TypeError, ValueError):
        raise ValueError("%s must be a number" % what)
    if not math.isfinite(out):
        raise ValueError("%s must be finite" % what)
    return out


def _licence_ok(value):
    text = str(value or "").strip().lower()
    return bool(text) and any(
        text == ok or text.startswith(ok + " ")
        or text.startswith(ok + "(")
        for ok in _OK_LICENCES)


def _read_point(raw):
    if isinstance(raw, dict):
        point = {"x": _num(raw.get("x"), "x"),
                 "y": _num(raw.get("y"), "y"),
                 "t": raw.get("t"),
                 "pressure": raw.get("pressure"),
                 "pen_down": raw.get("pen_down", True)}
    elif isinstance(raw, (list, tuple)) and 2 <= len(raw) <= 4:
        point = {"x": _num(raw[0], "x"),
                 "y": _num(raw[1], "y"),
                 "t": raw[2] if len(raw) > 2 else None,
                 "pressure": raw[3] if len(raw) > 3 else None,
                 "pen_down": True}
    else:
        raise ValueError(
            "point must be {x, y, t?, pressure?, pen_down?} "
            "or (x, y[, t[, pressure]])")
    if point["t"] is not None:
        point["t"] = _num(point["t"], "t")
    if point["pressure"] is not None:
        point["pressure"] = _num(point["pressure"], "pressure")
        if not 0.0 <= point["pressure"] <= 1.0:
            raise ValueError("pressure out of range 0..1")
    point["pen_down"] = bool(point["pen_down"])
    return point


def _ink_segments(strokes):
    """تحقق من الضربات الخام -> مقاطع حبر (pen_down=False
    يقسم الضربة)، والزمن المفقود يُركَّب من طول القوس
    بسرعة 260 بكسل/ث."""
    if not isinstance(strokes, (list, tuple)) or not strokes:
        raise ValueError("strokes must be a non-empty list")
    if len(strokes) > STROKEIR_MAX_STROKES:
        raise ValueError("strokes budget: at most %d"
                         % STROKEIR_MAX_STROKES)
    segments, pen_up, total = [], 0, 0
    for raw_stroke in strokes:
        if not isinstance(raw_stroke, (list, tuple)) \
                or not raw_stroke:
            raise ValueError("each stroke must be a point list")
        current = []
        for raw in raw_stroke:
            point = _read_point(raw)
            total += 1
            if not point["pen_down"]:
                pen_up += 1
                if len(current) >= 2:
                    segments.append(current)
                current = []
                continue
            current.append(point)
        if len(current) >= 2:
            segments.append(current)
        elif current:
            raise ValueError(
                "each stroke needs >=2 pen-down points")
    if not segments:
        raise ValueError("no pen-down strokes")
    if total > STROKEIR_MAX_POINTS:
        raise ValueError("points budget: at most %d"
                         % STROKEIR_MAX_POINTS)
    clock = 0.0
    for segment in segments:
        last_t = None
        for i, point in enumerate(segment):
            if point["t"] is None:
                if i == 0:
                    point["t"] = clock
                else:
                    prev = segment[i - 1]
                    step = math.hypot(point["x"] - prev["x"],
                                      point["y"] - prev["y"])
                    point["t"] = prev["t"] + step / _SYNTH_SPEED
            if last_t is not None and point["t"] < last_t:
                raise ValueError(
                    "time must be non-decreasing within "
                    "a stroke")
            last_t = point["t"]
        clock = max(clock, segment[-1]["t"] + _STROKE_GAP)
    return segments, pen_up


def _smooth(values, window):
    """تنعيم سافيتزكي-غولاي (تربيعي) من الصفر؛ الطرفان
    محفوظان حرفيًا والحواف منعكسة بالتثبيت."""
    kernels = {1: None,
               3: (1.0 / 3, 1.0 / 3, 1.0 / 3),
               5: (-3.0 / 35, 12.0 / 35, 17.0 / 35,
                   12.0 / 35, -3.0 / 35),
               7: (-2.0 / 21, 3.0 / 21, 6.0 / 21, 7.0 / 21,
                   6.0 / 21, 3.0 / 21, -2.0 / 21)}
    if window not in kernels:
        raise ValueError("smoothing_window must be 1, 3, 5 or 7")
    if window == 1 or len(values) < 3:
        return list(values)
    kernel = kernels[window]
    half = window // 2
    padded = [values[min(max(i, 0), len(values) - 1)]
              for i in range(-half, len(values) + half)]
    out = [sum(kernel[j] * padded[i + j]
               for j in range(window))
           for i in range(len(values))]
    out[0], out[-1] = values[0], values[-1]
    return out


def stroke_ir_compile(strokes, source=None, smoothing_window=5,
                      baseline_y=None, base_width=6.0,
                      min_width=1.5, max_width=12.0):
    """جمّع ضربات قلم مؤقّتة إلى تمثيل وسيط متحقق منه.

    ``strokes``: قائمة ضربات، كل ضربة قائمة نقاط
    {x, y, t?, pressure?, pen_down?} أو (x, y[, t[,
    pressure]]). الزمن المفقود يُركَّب من طول القوس؛
    الضغط خارج 0..1 والزمن غير الرتيب يُرفضان. ``source``
    قاموس مصدر الترخيص {engine, licence, weights_licence}
    (يُسجَّل حرفيًا؛ الأوزان المجهولة تُعلَّم في
    ``licence_flags``). يرجع التمثيل: نقاط منعّمة بسرعة/
    عرض لكل نقطة، خط شريط خارجي لكل ضربة، طول قوس، مدة،
    صندوق إحاطة، عدّات، width_mode (pressure|speed|mixed)،
    نص SVG متحرك، وsha256 للتمثيل القانوني.
    """
    base_width = _num(base_width, "base_width")
    min_width = _num(min_width, "min_width")
    max_width = _num(max_width, "max_width")
    if not 0.5 <= min_width <= base_width <= max_width <= 60.0:
        raise ValueError(
            "widths must satisfy 0.5 <= min <= base <= max "
            "<= 60")
    if baseline_y is not None:
        baseline_y = _num(baseline_y, "baseline_y")
    segments, pen_up = _ink_segments(strokes)
    offset = 0.0
    if baseline_y is not None:
        bottoms = sorted(max(p["y"] for p in seg)
                         for seg in segments)
        middle = len(bottoms) // 2
        median = bottoms[middle] if len(bottoms) % 2 else (
            bottoms[middle - 1] + bottoms[middle]) / 2.0
        offset = baseline_y - median
    pressures = [p["pressure"] for seg in segments for p in seg]
    if all(p is not None for p in pressures):
        width_mode = "pressure"
    elif all(p is None for p in pressures):
        width_mode = "speed"
    else:
        width_mode = "mixed"
    out_strokes, total_length, max_speed = [], 0.0, 0.0
    all_x, all_y = [], []
    for segment in segments:
        xs = _smooth([p["x"] for p in segment],
                     smoothing_window)
        ys = [y + offset for y in _smooth(
            [p["y"] for p in segment], smoothing_window)]
        points, length = [], 0.0
        for i, raw in enumerate(segment):
            if i == 0:
                speed = 0.0
            else:
                step = math.hypot(xs[i] - xs[i - 1],
                                  ys[i] - ys[i - 1])
                length += step
                dt = raw["t"] - segment[i - 1]["t"]
                speed = step / dt if dt > 0 else (
                    0.0 if step == 0 else float("inf"))
                if not math.isfinite(speed):
                    raise ValueError(
                        "zero time step with movement: "
                        "speed undefined")
            max_speed = max(max_speed, speed)
            if raw["pressure"] is not None:
                width = min_width + (max_width - min_width) \
                    * raw["pressure"]
            else:
                width = min_width + (max_width - min_width) \
                    * math.exp(-speed / 600.0)
                width = min(width, base_width * 1.6)
            points.append({
                "x": round(xs[i], 3), "y": round(ys[i], 3),
                "t": round(raw["t"], 4),
                "pressure": (None if raw["pressure"] is None
                             else round(raw["pressure"], 4)),
                "speed": round(speed, 2),
                "width": round(width, 3)})
            all_x.append(xs[i])
            all_y.append(ys[i])
        left, right = [], []
        for i, point in enumerate(points):
            a = points[max(i - 1, 0)]
            b = points[min(i + 1, len(points) - 1)]
            dx, dy = b["x"] - a["x"], b["y"] - a["y"]
            norm = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / norm, dx / norm
            half = point["width"] / 2.0
            left.append([round(point["x"] + nx * half, 3),
                         round(point["y"] + ny * half, 3)])
            right.append([round(point["x"] - nx * half, 3),
                          round(point["y"] - ny * half, 3)])
        total_length += length
        out_strokes.append({
            "points": points,
            "outline": left + right[::-1],
            "arc_length": round(length, 3),
            "start_s": points[0]["t"],
            "end_s": points[-1]["t"],
            "duration_s": round(points[-1]["t"]
                                - points[0]["t"], 4),
            "bbox": [round(min(p["x"] for p in points), 3),
                     round(min(p["y"] for p in points), 3),
                     round(max(p["x"] for p in points), 3),
                     round(max(p["y"] for p in points), 3)]})
    start = min(s["start_s"] for s in out_strokes)
    end = max(s["end_s"] for s in out_strokes)
    bbox = [round(min(all_x), 3), round(min(all_y), 3),
            round(max(all_x), 3), round(max(all_y), 3)]
    source = dict(source) if isinstance(source, dict) else (
        {"engine": source} if source else {})
    flags = []
    if not _licence_ok(source.get("licence")):
        flags.append("engine-licence-unknown")
    if not _licence_ok(source.get("weights_licence")):
        flags.append("weights-unlicensed")
    params = {"smoothing_window": smoothing_window,
              "baseline_y": baseline_y,
              "base_width": base_width,
              "min_width": min_width, "max_width": max_width}
    widths = [p["width"] for s in out_strokes
              for p in s["points"]]
    ir = {"status": "completed", "source": source,
          "licence_flags": flags, "params": params,
          "width_mode": width_mode,
          "stroke_count": len(out_strokes),
          "point_count": sum(len(s["points"])
                             for s in out_strokes),
          "pen_up_points": pen_up,
          "duration_s": round(end - start, 4),
          "arc_length": round(total_length, 3),
          "max_speed": round(max_speed, 2),
          "mean_width": round(sum(widths) / len(widths), 3),
          "baseline_offset": round(offset, 3),
          "bbox": bbox, "strokes": out_strokes}
    ir["svg"] = _animated_svg(ir)
    canonical = json.dumps(
        {k: ir[k] for k in ir if k != "svg"},
        sort_keys=True, ensure_ascii=False)
    ir["sha256"] = hashlib.sha256(
        canonical.encode("utf-8")).hexdigest()
    return ir


def _animated_svg(ir):
    """SVG متحرك حتمي: كل مسار ضربة يرسم نفسه بـ
    stroke-dashoffset، مؤخرًا وممدودًا بتوقيته في التمثيل."""
    x0, y0, x1, y1 = ir["bbox"]
    pad = 20.0
    width = max(x1 - x0 + 2 * pad, 1.0)
    height = max(y1 - y0 + 2 * pad, 1.0)
    start = min(s["start_s"] for s in ir["strokes"])
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" '
        'viewBox="%.2f %.2f %.2f %.2f" width="%d" height="%d">'
        % (x0 - pad, y0 - pad, width, height,
           round(width), round(height)),
        "<style>.s{fill:none;stroke:#1a1a2e;"
        "stroke-linecap:round;stroke-linejoin:round}"
        "@keyframes draw{to{stroke-dashoffset:0}}</style>"]
    for stroke in ir["strokes"]:
        mean_w = sum(p["width"] for p in stroke["points"]) \
            / len(stroke["points"])
        path = "M " + " L ".join(
            "%.2f %.2f" % (p["x"], p["y"])
            for p in stroke["points"])
        lines.append(
            '<path class="s" d="%s" stroke-width="%.2f" '
            'stroke-dasharray="%.2f" stroke-dashoffset="%.2f" '
            'style="animation:draw %.3fs linear %.3fs forwards"/>'
            % (path, mean_w, stroke["arc_length"],
               stroke["arc_length"],
               max(stroke["duration_s"], 0.01),
               stroke["start_s"] - start))
    lines.append("</svg>")
    return "\n".join(lines)


def stroke_ir_png_bytes(strokes, source=None, **params):
    """بايتات PNG لأشرطة الضربات المجمّعة (مملوءة)،
    مقيّسة لتناسب 900x520؛ حتمية لنفس التمثيل."""
    from PIL import Image, ImageDraw
    ir = stroke_ir_compile(strokes, source=source, **params)
    x0, y0, x1, y1 = ir["bbox"]
    scale = min(860.0 / max(x1 - x0, 1.0),
                480.0 / max(y1 - y0, 1.0))
    img = Image.new("RGB", (900, 520), (245, 243, 238))
    draw = ImageDraw.Draw(img)
    for stroke in ir["strokes"]:
        poly = [(20 + (x - x0) * scale, 20 + (y - y0) * scale)
                for x, y in stroke["outline"]]
        draw.polygon(poly, fill=(26, 26, 46))
        for point in (stroke["points"][0],
                      stroke["points"][-1]):
            cx = 20 + (point["x"] - x0) * scale
            cy = 20 + (point["y"] - y0) * scale
            r = max(point["width"] * scale / 2.0, 1.0)
            draw.ellipse([cx - r, cy - r, cx + r, cy + r],
                         fill=(26, 26, 46))
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def _raw_findings(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    film = d.get("film") if isinstance(d, dict) else {}
    film = film if isinstance(film, dict) else {}
    source = d.get("source") if isinstance(d, dict) else None
    source = source if isinstance(source, dict) else {}
    strokes = d.get("strokes") if isinstance(d, dict) else None
    params = d.get("params") if isinstance(d, dict) else {}
    params = params if isinstance(params, dict) else {}
    rendered = d.get("rendered") if isinstance(d, dict) else {}
    rendered = rendered if isinstance(rendered, dict) else {}
    complete = True
    facts = {"stroke_count": rendered.get("stroke_count"),
             "point_count": rendered.get("point_count"),
             "duration_s": rendered.get("duration_s"),
             "arc_length": rendered.get("arc_length"),
             "width_mode": rendered.get("width_mode"),
             "max_speed": rendered.get("max_speed"),
             "bbox": rendered.get("bbox"),
             "sha256": rendered.get("sha256")}
    if not str(film.get("name", "") or "").strip():
        add("strokeir-film-undeclared", "error",
            "film not declared", "declare film.name", "declared")
        complete = False
    if not str(source.get("engine", "") or "").strip():
        add("strokeir-source-undeclared", "error",
            "stroke source engine not declared",
            "declare source.engine", "declared")
        complete = False
    if not _licence_ok(source.get("licence")):
        add("strokeir-licence-unknown", "error",
            "engine licence %r unknown/unlicensed"
            % (source.get("licence"),),
            "declare a known licence for the engine",
            "licence")
        complete = False
    if not _licence_ok(source.get("weights_licence")):
        add("strokeir-weights-unlicensed", "error",
            "weights licence %r unknown/unlicensed; model "
            "weights are DO-NOT-EMBED until licensed"
            % (source.get("weights_licence"),),
            "declare weights_licence (or none-used)",
            "licence")
        complete = False
    raw_points = 0
    if isinstance(strokes, (list, tuple)):
        raw_points = sum(len(s) for s in strokes
                         if isinstance(s, (list, tuple)))
    strokes_ok = True
    if not isinstance(strokes, (list, tuple)) \
            or len(strokes) < STROKEIR_MIN_STROKES:
        add("strokeir-too-few-strokes", "error",
            "need >=%d strokes" % STROKEIR_MIN_STROKES,
            "declare the timed strokes", "strokes")
        complete = False
        strokes_ok = False
    elif raw_points < STROKEIR_MIN_POINTS:
        add("strokeir-too-few-points", "error",
            "need >=%d points, got %d"
            % (STROKEIR_MIN_POINTS, raw_points),
            "capture more pen points", "strokes")
        complete = False
        strokes_ok = False
    if strokes_ok:
        try:
            proof = stroke_ir_compile(
                strokes, source=source, **params)
        except (ValueError, TypeError) as exc:
            proof = None
            text = str(exc)
            if "pressure" in text:
                code, guarantee = ("strokeir-pressure-range",
                                   "width")
            elif "time" in text or "speed" in text:
                code, guarantee = ("strokeir-time-order",
                                   "timing")
            else:
                code, guarantee = ("strokeir-invalid-input",
                                   "strokes")
            add(code, "error", text,
                "fix the strokes inside the IR contract",
                guarantee)
            complete = False
        if proof is not None:
            if rendered.get("sha256") != proof["sha256"]:
                add("strokeir-rendered-mismatch", "error",
                    "shipped IR is not the re-derived "
                    "stroke IR",
                    "ship stroke_ir_compile(...) verbatim",
                    "output")
                complete = False
            elif any(rendered.get(key) != proof[key]
                     for key in ("stroke_count",
                                 "point_count", "duration_s",
                                 "arc_length", "width_mode",
                                 "bbox")):
                add("strokeir-measured-mismatch", "error",
                    "shipped IR facts differ from the "
                    "re-derived measurements",
                    "ship the measured facts verbatim",
                    "output")
                complete = False
            if proof["width_mode"] != "pressure":
                add("strokeir-pressure-missing", "warning",
                    "width mode is %s, not real pressure"
                    % proof["width_mode"],
                    "capture pressure or accept speed-"
                    "derived width", "width")
            if proof["max_speed"] > STROKEIR_FAST_WARN:
                add("strokeir-very-fast", "warning",
                    "max pen speed %.0f px/s is very fast"
                    % proof["max_speed"],
                    "check the timing is real", "timing")
            if max(proof["bbox"][2] - proof["bbox"][0],
                   proof["bbox"][3] - proof["bbox"][1]) \
                    > STROKEIR_BBOX_WARN:
                add("strokeir-huge-bbox", "warning",
                    "stroke bbox %s is huge" % (proof["bbox"],),
                    "check the coordinate scale", "strokes")
            if proof["point_count"] > STROKEIR_MANY_POINTS_WARN:
                add("strokeir-many-points", "warning",
                    "%d points is a lot to ship"
                    % proof["point_count"],
                    "decimate before shipping", "strokes")
    statuses = []
    for status in (d.get("status") if isinstance(d, dict)
                   else None, rendered.get("status")):
        if status is not None and status not in statuses:
            statuses.append(status)
    if not statuses:
        statuses = [None]
    for status in statuses:
        if status not in STROKEIR_STATUSES:
            add("strokeir-status-unknown", "error",
                "job status %r is not completed/failed"
                % (status,), "report the job status honestly",
                "output")
            complete = False
        elif status == "failed":
            add("strokeir-output-failed", "error",
                "the stroke-IR job failed",
                "fix the job before shipping", "output")
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    verified = complete and errors == 0 and warnings == 0
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    raw_codes = {f["code"] for f in raw}
    waived, extra = [], []
    for entry in accepted or []:
        entry = entry if isinstance(entry, dict) else {}
        code = entry.get("code")
        reason = str(entry.get("reason", "") or "").strip()
        if not reason:
            extra.append({
                "code": "strokeir-accept-no-reason",
                "severity": "error",
                "message": "finding %r is accepted with "
                           "no reason" % (code,),
                "hint": "accept only with exact code + "
                        "reason", "guarantee": "accepted"})
        elif code not in raw_codes:
            extra.append({
                "code": "strokeir-accept-unknown-code",
                "severity": "error",
                "message": "accepted code %r matches no "
                           "finding" % (code,),
                "hint": "accept only a finding actually "
                        "raised", "guarantee": "accepted"})
        elif code not in waived:
            waived.append(code)
    final = [f for f in raw if f["code"] not in waived]
    return final + extra, waived


def _evaluate(d):
    raw, complete, verified, facts = _raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) else []
    accepted = accepted if isinstance(accepted, list) else []
    final, waived = _apply_accepted(raw, accepted)
    return final, waived, complete, verified, facts


def _normalise(d):
    if not isinstance(d, dict):
        raise ValueError("strokeir bundle must be a dict")
    film = d.get("film") if isinstance(d.get("film"), dict) \
        else {}
    rendered = dict(d.get("rendered") or {})
    accepted = []
    for a in d.get("accepted", []) or []:
        a = a if isinstance(a, dict) else {}
        accepted.append({"code": a.get("code"),
                         "reason": a.get("reason")})
    return {"film": {"name": film.get("name")},
            "source": d.get("source"),
            "strokes": d.get("strokes"),
            "params": d.get("params") or {},
            "rendered": rendered,
            "status": d.get("status",
                            rendered.get("status")),
            "accepted": accepted}


def strokeir_plan(d):
    """خطّط بوابة stroke-IR (نموذج longhand — نموذج فقط،
    محرك الخطاط وأوزانه DO-NOT-EMBED). ``d`` هي
    {"film": {"name"}, "source": {"engine", "licence",
    "weights_licence"}, "strokes": [...], "params": {...},
    "rendered": <مخرج stroke_ir_compile>, "status",
    "accepted": [...]}. الجاهزية تحتاج صفر أخطاء واكتمالًا
    وتحققًا (التمثيل والتوقيت ووضع العرض والهاش معاد
    اشتقاقها)."""
    normalised = _normalise(d)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "strokeir", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "strokeir_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "strokeir_verified": verified,
        "facts": facts})
    return normalised


def strokeir_check(plan):
    """تحقق من قاموس :func:`strokeir_plan`؛ النتائج معاد
    اشتقاقها ولا تُؤخذ من الخطة."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "strokeir":
        raise ValueError("not a strokeir_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "strokeir_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "strokeir_verified": verified,
            "facts": facts,
            "coverage": strokeir_coverage()}


def strokeir_report(plan):
    """نتيجة البوابة + عدّ لكل كود لشغل واحد."""
    result = strokeir_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = strokeir_text(plan)
    return result


def strokeir_text(plan):
    """سطر ملخص + سطر لكل نتيجة."""
    result = strokeir_check(plan)
    lines = ["strokeir: %d error(s), %d warning(s), "
             "strokeir_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["strokeir_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def strokeir_coverage():
    """الضمانات الست، كلها منفذة، وتغطية خط إنتاج صريحة:
    stroke_ir_compile/png_bytes تنعّمان وتسوّيان وتوسّعان
    وتخطّطان وتؤقّتان الضربات حقًا؛ أن تُقرأ خط يد جميلًا
    يبقى عملًا بشريًا، ولا يُدّعى تعرّف."""
    pipeline = [
        ("declared", "covered",
         "film and source declared"),
        ("strokes", "covered",
         "points validated, pen-up split"),
        ("timing", "covered",
         "non-decreasing t, SVG timing"),
        ("width", "covered",
         "pressure or speed, mode declared"),
        ("licence", "covered",
         "engine + weights provenance"),
        ("output", "covered", "IR re-derived, sha pinned"),
    ]
    return {"total": len(STROKEIR_GUARANTEES),
            "enforced": len(STROKEIR_GUARANTEES),
            "guarantees": [g[0]
                           for g in STROKEIR_GUARANTEES],
            "pipeline": [{"stage": stage, "status": status,
                          "note": note}
                         for stage, status, note in pipeline]}


def _handler(payload):
    """حزمة كاملة، أو {strokes, params?, film, source}
    فيُجمَّع التمثيل هنا (mode: "measure")؛ بلا مخرج وبلا
    ضربات تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("strokeir needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("strokes"):
            raise ValueError(
                "strokeir needs rendered, or strokes")
        bundle["rendered"] = stroke_ir_compile(
            bundle["strokes"], source=bundle.get("source"),
            **(bundle.get("params") or {}))
        bundle.setdefault("status",
                          bundle["rendered"]["status"])
        mode = "measure"
    report = strokeir_report(strokeir_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة التمثيل الوسيط لضربات القلم المؤقّتة: "
        "تُجمَّع ضربات {x,y,t,pressure?} بتنعيم "
        "سافيتزكي-غولاي وتسوية خط قاعدة وعرض من ضغط "
        "حقيقي أو مشتق من السرعة (الوضع معلن) وشريط "
        "مملوء لكل ضربة وSVG متحرك بالتوقيت وهاش مثبّت، "
        "ومصدر ترخيص المحرك والأوزان جزء من الحزمة — "
        "الأوزان المجهولة تُحجب؛ بخلاف ترتيب ظهور "
        "الضربات، هذه تجمّع إدخال القلم نفسه وتحكم عليه",
        "film{name}, source{engine,licence,"
        "weights_licence}, strokes[], params?, rendered? "
        "| strokes, accepted?"),
}
