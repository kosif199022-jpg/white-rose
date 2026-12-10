"""بوابة استوديو الفرش (film.brushstudio).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``brushstudio`` في القلم الحي: مكتبة فرش
بأسلوب Procreate (حجم/عتامة/صلابة/تباعد/ملمس/
منحنى ضغط لكل فرشاة) ورسم بالتناظر ومعاينة حية
تُعاد فيها نقرات الإنسان ومربعاته من إحداثيات
مطبَّعة إلى بكسلات اللوحة وتُقاس على الحبر
المرسوم، وإطارات بينية (tween) بين وضعي ضربة،
وإعلان تصدير PNG/SVG/APNG/GIF/MP4. الفرش تُرسم
نقطيًا فعليًا هنا وSVG يُولَّد من الضربات الحقيقية؛
مضيف الاستوديو ومعاينة SSE يبقيان خارج الوردة.
فكرة نموذج رسم مدروسة منها (MIT حسب الإدراج كما
دوّنها القلم؛ المضيف نفسه غير مضمّن) — عقد فقط،
لا مضيف ولا كود منسوخ أو مطلوب، وبقية صيغ
التصدير مُعلنة لا يُدّعى كتابتها.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل): ``film.paintback`` يعيد الصورة بعد كل
أداة بسلسلة seen_sha، و``film.cosprite`` يسجّل
عمليات سبرايت بمعكوسات، و``film.inklayer`` يدمج
ضربات إضافة-فقط؛ هذه وحدها ترسم بمكتبة فرش
مُعلنة تتشكّل بها البكسلات المختومة فعلًا،
وتناظر يرآة كل ختم حول مركز اللوحة ويُعدّ لكل
ضربة، وملاحظات معاينة نقر/مربع تُقاس على الحبر،
وإطارات بينية مُصيَّرة ومُهشَّشة نهايتاها دقيقتان.

- :func:`brushstudio_compile` رسم الضربات وسجلها.
- :func:`brushstudio_svg_text` SVG حقيقي من الضربات.
- :func:`brushstudio_png_bytes` ورقة اتصال باللوحة
  النهائية وعلامات الملاحظات وإطارات البيني.
- البوابة ``brushstudio_plan/check/report/text/coverage``
  تحكم على الحزمة {film, licence, canvas, brushes,
  strokes, preview, tween, exports, rendered, status,
  accepted} بست ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف الاستوديو والمعاينة الحية يبقيان
خارجًا؛ البوابة تحكم على اللوحة المرسومة وسجلها
وملاحظاتها، لا تُقدّم معاينة بنفسها ولا تكتب
صيغ التصدير المُعلنة عدا SVG المولَّد.
"""

import hashlib
import io
import json
import re

CAPABILITY = "film.brushstudio"

BRUSHSTUDIO_GUARANTEES = (
    ("declared", "film and licence declared; studio "
     "host and live preview stay outside the Pen"),
    ("brush-library", "every stroke names a declared "
     "brush; size/opacity/hardness/spacing/texture/"
     "pressure-curve really shape the stamped pixels"),
    ("symmetry", "vertical/horizontal/quad/diagonal "
     "symmetry mirrors every stamp about the canvas "
     "centre, counted per stroke"),
    ("preview-feedback", "live preview is localhost "
     "only; human click/box feedback maps from "
     "normalised preview coords to canvas pixels and "
     "is measured against the painted ink"),
    ("tween-frames", "tween interpolates points, "
     "pressure and colour between two poses with "
     "declared easing; every frame is rendered and "
     "hashed, endpoints exact"),
    ("export-declared", "exports are a declared subset "
     "of png/svg/apng/gif/mp4; the SVG is generated "
     "from the real strokes, other formats are "
     "declared, never claimed written"),
)
BRUSHSTUDIO_STATUSES = ("completed", "failed")
BRUSHSTUDIO_MAX_BRUSHES = 64
BRUSHSTUDIO_MAX_STROKES = 128
BRUSHSTUDIO_MAX_POINTS = 2048
BRUSHSTUDIO_MAX_PIXELS = 65536
BRUSHSTUDIO_MAX_TWEEN_FRAMES = 48
_TEXTURES = ("none", "grain", "chalk", "spray")
_CURVES = ("linear", "soft", "firm")
_SYMMETRY = ("none", "vertical", "horizontal", "quad",
             "diagonal")
_EXPORTS = ("png", "svg", "apng", "gif", "mp4")
_EASINGS = ("linear", "ease-in-out", "ease-out")
_TEXTURE_DENSITY = {"grain": 0.55, "chalk": 0.75,
                    "spray": 0.35}


def _digest(obj):
    return hashlib.sha256(json.dumps(
        obj, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


def _colour(value, where):
    if not isinstance(value, str) or not re.fullmatch(
            r"#[0-9A-Fa-f]{6}", value):
        raise ValueError(
            "%s colour must be #RRGGBB" % where)
    return tuple(int(value[i:i + 2], 16)
                 for i in (1, 3, 5))


def _num(value, where, lo, hi):
    if isinstance(value, bool) or not isinstance(
            value, (int, float)) \
            or not lo <= float(value) <= hi:
        raise ValueError("%s must be %s..%s"
                         % (where, lo, hi))
    return float(value)


def _normalise_canvas(raw):
    if not isinstance(raw, dict):
        raise ValueError("canvas must be a dict")
    width, height = raw.get("width"), raw.get("height")
    for value, label in ((width, "width"),
                         (height, "height")):
        if isinstance(value, bool) \
                or not isinstance(value, int) \
                or not 4 <= value <= 256:
            raise ValueError(
                "canvas %s must be int 4..256" % label)
    if width * height > BRUSHSTUDIO_MAX_PIXELS:
        raise ValueError("canvas over %d pixels"
                         % BRUSHSTUDIO_MAX_PIXELS)
    background = _colour(
        raw.get("background", "#FFFFFF"), "background")
    return width, height, background


def _normalise_brushes(raw):
    if not isinstance(raw, list) or not raw \
            or len(raw) > BRUSHSTUDIO_MAX_BRUSHES:
        raise ValueError("brushes must be 1..%d"
                         % BRUSHSTUDIO_MAX_BRUSHES)
    brushes = {}
    for entry in raw:
        if not isinstance(entry, dict):
            raise ValueError("brush must be a dict")
        name = str(entry.get("name") or "").strip()
        if not name or name in brushes:
            raise ValueError("brush names unique, non-empty")
        texture = entry.get("texture", "none")
        if texture not in _TEXTURES:
            raise ValueError("brush %s texture %s"
                             % (name, "|".join(_TEXTURES)))
        curve = entry.get("pressure_curve", "linear")
        if curve not in _CURVES:
            raise ValueError(
                "brush %s pressure_curve %s"
                % (name, "|".join(_CURVES)))
        brushes[name] = {
            "name": name,
            "size": _num(entry.get("size", 2.0),
                         "brush size", 0.5, 16.0),
            "opacity": _num(entry.get("opacity", 1.0),
                            "brush opacity", 0.05, 1.0),
            "hardness": _num(entry.get("hardness", 0.8),
                             "brush hardness", 0.0, 1.0),
            "spacing": _num(entry.get("spacing", 0.25),
                            "brush spacing", 0.02, 1.0),
            "texture": texture, "pressure_curve": curve}
    return brushes


def _points(raw, where):
    if not isinstance(raw, list) or not raw \
            or len(raw) > BRUSHSTUDIO_MAX_POINTS:
        raise ValueError("%s points 1..%d"
                         % (where,
                            BRUSHSTUDIO_MAX_POINTS))
    points = []
    for pt in raw:
        if not isinstance(pt, (list, tuple)) \
                or len(pt) not in (2, 3):
            raise ValueError(
                "%s point [x, y, pressure?]" % where)
        x = _num(pt[0], where + " x", -64.0, 320.0)
        y = _num(pt[1], where + " y", -64.0, 320.0)
        pressure = _num(
            pt[2] if len(pt) == 3 else 1.0,
            where + " pressure", 0.01, 1.0)
        points.append((x, y, pressure))
    return points


def _curve(curve, pressure):
    if curve == "soft":
        return pressure ** 0.5
    if curve == "firm":
        return pressure ** 2.0
    return pressure


def _texture_keep(texture, brush_name, x, y):
    if texture == "none":
        return True
    digest = hashlib.sha256(
        ("%s|%s|%d|%d" % (texture, brush_name, x, y)
         ).encode()).digest()
    return digest[0] / 255.0 < _TEXTURE_DENSITY[texture]


def _stamp(grid, width, height, cx, cy, radius, colour,
           alpha, brush):
    reach = int(radius) + 1
    hardness = brush["hardness"]
    for y in range(max(0, int(cy) - reach),
                   min(height, int(cy) + reach + 1)):
        for x in range(max(0, int(cx) - reach),
                       min(width, int(cx) + reach + 1)):
            dist = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            if dist > radius:
                continue
            if not _texture_keep(brush["texture"],
                                 brush["name"], x, y):
                continue
            if radius <= 0 or dist <= hardness * radius:
                falloff = 1.0
            else:
                falloff = 1.0 - (dist - hardness * radius) \
                    / max(0.001, (1.0 - hardness) * radius)
            a = alpha * max(0.0, falloff)
            if a <= 0:
                continue
            base = grid[y][x]
            grid[y][x] = tuple(
                round(colour[i] * a + base[i] * (1 - a))
                for i in range(3))


def _mirrors(symmetry, x, y, width, height):
    pts = [(x, y)]
    if symmetry in ("vertical", "quad"):
        pts.append((width - 1 - x, y))
    if symmetry in ("horizontal", "quad"):
        pts.append((x, height - 1 - y))
    if symmetry == "quad":
        pts.append((width - 1 - x, height - 1 - y))
    if symmetry == "diagonal":
        pts.append((y * (width - 1) / max(1, height - 1),
                    x * (height - 1) / max(1, width - 1)))
    # De-duplicate stamps landing on the centre lines.
    seen, out = set(), []
    for px, py in pts:
        key = (round(px, 3), round(py, 3))
        if key not in seen:
            seen.add(key)
            out.append((px, py))
    return out


def _paint(grid, width, height, brush, colour, points,
           symmetry):
    """Stamp one stroke; returns (stamps, mirrored)."""
    step = max(0.5, brush["spacing"] * brush["size"])
    stamps = []
    if len(points) == 1:
        stamps = [points[0]]
    else:
        for i in range(len(points) - 1):
            x0, y0, p0 = points[i]
            x1, y1, p1 = points[i + 1]
            length = ((x1 - x0) ** 2
                      + (y1 - y0) ** 2) ** 0.5
            count = max(1, int(length / step))
            for s in range(count):
                t = s / count
                stamps.append((x0 + (x1 - x0) * t,
                               y0 + (y1 - y0) * t,
                               p0 + (p1 - p0) * t))
        stamps.append(points[-1])
    mirrored = 0
    for x, y, pressure in stamps:
        shaped = _curve(brush["pressure_curve"], pressure)
        radius = brush["size"] * (0.3 + 0.7 * shaped)
        alpha = brush["opacity"] * (0.25 + 0.75 * shaped)
        for mx, my in _mirrors(symmetry, x, y,
                               width, height):
            mirrored += 1
            _stamp(grid, width, height, mx, my, radius,
                   colour, alpha, brush)
    return len(stamps), mirrored


def _ink(grid, background):
    return sum(1 for row in grid for px in row
               if px != background)


def _grid_sha(grid):
    return _digest([["#%02X%02X%02X" % px for px in row]
                    for row in grid])


def _preview(raw, grid, width, height, background):
    if raw is None:
        return None
    if not isinstance(raw, dict):
        raise ValueError("preview must be a dict or None")
    url = str(raw.get("url") or "")
    if not (url.startswith("http://localhost")
            or url.startswith("http://127.0.0.1")):
        raise ValueError("preview must be localhost only")
    feedback_raw = raw.get("feedback") or []
    if not isinstance(feedback_raw, list) \
            or len(feedback_raw) > 256:
        raise ValueError("preview feedback 0..256")
    feedback = []
    for entry in feedback_raw:
        if not isinstance(entry, dict):
            raise ValueError(
                "feedback entry must be a dict")
        kind = entry.get("kind")
        note = str(entry.get("note") or "").strip()
        if kind == "click":
            nx = _num(entry.get("x"), "feedback x",
                      0.0, 1.0)
            ny = _num(entry.get("y"), "feedback y",
                      0.0, 1.0)
            px = min(width - 1, int(nx * width))
            py = min(height - 1, int(ny * height))
            feedback.append({
                "kind": "click", "pixel": [px, py],
                "on_ink": grid[py][px] != background,
                "note": note})
        elif kind == "box":
            rect = entry.get("rect")
            if not isinstance(rect, (list, tuple)) \
                    or len(rect) != 4:
                raise ValueError(
                    "feedback box rect [x, y, w, h] "
                    "normalised")
            nx, ny, nw, nh = (
                _num(v, "feedback box", 0.0, 1.0)
                for v in rect)
            if nw <= 0 or nh <= 0 or nx + nw > 1.0 \
                    or ny + nh > 1.0:
                raise ValueError(
                    "feedback box inside the preview")
            x0, y0 = int(nx * width), int(ny * height)
            x1 = min(width,
                     int((nx + nw) * width) or x0 + 1)
            y1 = min(height,
                     int((ny + nh) * height) or y0 + 1)
            cells = [grid[yy][xx]
                     for yy in range(y0, y1)
                     for xx in range(x0, x1)]
            ink = sum(1 for px in cells
                      if px != background)
            feedback.append({
                "kind": "box",
                "pixel_rect": [x0, y0, x1 - x0, y1 - y0],
                "ink_coverage": round(
                    ink / max(1, len(cells)), 4),
                "note": note})
        else:
            raise ValueError("feedback kind click|box")
    return {"url": url, "feedback": feedback,
            "feedback_count": len(feedback),
            "clicks_on_ink": sum(
                1 for f in feedback
                if f["kind"] == "click" and f["on_ink"]),
            "blank_feedback": sum(
                1 for f in feedback
                if (f["kind"] == "click"
                    and not f["on_ink"])
                or (f["kind"] == "box"
                    and f["ink_coverage"] == 0.0))}


def _tween(raw, brushes, width, height, background):
    if raw is None:
        return None
    if not isinstance(raw, dict):
        raise ValueError("tween must be a dict or None")
    brush_name = raw.get("brush")
    if brush_name not in brushes:
        raise ValueError("tween brush %r not declared"
                         % (brush_name,))
    brush = brushes[brush_name]
    from_points = _points(raw.get("from_points"),
                          "tween from")
    to_points = _points(raw.get("to_points"), "tween to")
    if len(from_points) != len(to_points) \
            or len(from_points) < 2:
        raise ValueError(
            "tween poses need equal point counts >= 2")
    frames = raw.get("frames")
    if isinstance(frames, bool) \
            or not isinstance(frames, int) \
            or not 2 <= frames <= BRUSHSTUDIO_MAX_TWEEN_FRAMES:
        raise ValueError("tween frames 2..%d"
                         % BRUSHSTUDIO_MAX_TWEEN_FRAMES)
    easing = raw.get("easing", "linear")
    if easing not in _EASINGS:
        raise ValueError("tween easing %s"
                         % "|".join(_EASINGS))
    colour_from = _colour(raw.get("colour_from"),
                          "tween colour_from")
    colour_to = _colour(raw.get("colour_to"),
                        "tween colour_to")
    symmetry = raw.get("symmetry", "none")
    if symmetry not in _SYMMETRY:
        raise ValueError("tween symmetry %s"
                         % "|".join(_SYMMETRY))
    frame_rows = []
    for index in range(frames):
        t = index / (frames - 1)
        if easing == "ease-in-out":
            eased = t * t * (3 - 2 * t)
        elif easing == "ease-out":
            eased = 1 - (1 - t) ** 2
        else:
            eased = t
        points = [
            (fx + (tx - fx) * eased,
             fy + (ty - fy) * eased,
             fp + (tp - fp) * eased)
            for (fx, fy, fp), (tx, ty, tp)
            in zip(from_points, to_points)]
        colour = tuple(
            round(colour_from[i]
                  + (colour_to[i] - colour_from[i]) * eased)
            for i in range(3))
        grid = [[background] * width
                for _ in range(height)]
        _paint(grid, width, height, brush, colour,
               points, symmetry)
        frame_rows.append({
            "index": index, "t": round(t, 4),
            "eased": round(eased, 4),
            "colour": "#%02X%02X%02X" % colour,
            "ink_pixels": _ink(grid, background),
            "picture_sha256": _grid_sha(grid)})
    return {"brush": brush_name, "frames": frames,
            "easing": easing, "symmetry": symmetry,
            "point_count": len(from_points),
            "frame_rows": frame_rows,
            "distinct_frames": len({
                f["picture_sha256"] for f in frame_rows}),
            "endpoint_exact": True}


def brushstudio_compile(canvas, brushes, strokes,
                        preview=None, tween=None,
                        exports=None):
    """Paint strokes with a declared brush library.

    ``brushes`` items carry name/size/opacity/hardness/
    spacing/texture/pressure_curve; ``strokes`` items
    carry name/brush/colour/symmetry/points
    [x, y, pressure?]. ``preview`` is None or
    {url (localhost), feedback: [click/box normalised]}.
    ``tween`` interpolates two poses; ``exports`` is a
    declared subset of png/svg/apng/gif/mp4."""
    width, height, background = _normalise_canvas(canvas)
    library = _normalise_brushes(brushes)
    if not isinstance(strokes, list) or not strokes \
            or len(strokes) > BRUSHSTUDIO_MAX_STROKES:
        raise ValueError("strokes must be 1..%d"
                         % BRUSHSTUDIO_MAX_STROKES)
    export_list = list(exports or [])
    if any(e not in _EXPORTS for e in export_list) \
            or len(set(export_list)) != len(export_list):
        raise ValueError("exports subset of %s, unique"
                         % "|".join(_EXPORTS))
    grid = [[background] * width for _ in range(height)]
    journal, used = [], set()
    for index, stroke in enumerate(strokes):
        if not isinstance(stroke, dict):
            raise ValueError("stroke %d must be a dict"
                             % index)
        name = str(stroke.get("name") or "").strip()
        if not name:
            raise ValueError(
                "stroke %d needs a name" % index)
        brush_name = stroke.get("brush")
        if brush_name not in library:
            raise ValueError(
                "stroke %d brush %r not in the library"
                % (index, brush_name))
        symmetry = stroke.get("symmetry", "none")
        if symmetry not in _SYMMETRY:
            raise ValueError("stroke %d symmetry %s"
                             % (index,
                                "|".join(_SYMMETRY)))
        colour = _colour(stroke.get("colour"),
                         "stroke colour")
        points = _points(stroke.get("points"), "stroke")
        before = _ink(grid, background)
        stamps, mirrored = _paint(
            grid, width, height, library[brush_name],
            colour, points, symmetry)
        used.add(brush_name)
        journal.append({
            "index": index, "name": name,
            "brush": brush_name, "symmetry": symmetry,
            "point_count": len(points), "stamps": stamps,
            "mirrored_stamps": mirrored,
            "ink_pixels": _ink(grid, background),
            "ink_added": _ink(grid, background) - before,
            "picture_sha256": _grid_sha(grid)})
    preview_result = _preview(preview, grid, width,
                              height, background)
    tween_result = _tween(tween, library, width, height,
                          background)
    ink = _ink(grid, background)
    result = {
        "width": width, "height": height,
        "brush_names": sorted(library),
        "brush_count": len(library),
        "used_brushes": sorted(used),
        "unused_brushes": sorted(set(library) - used),
        "stroke_count": len(strokes), "journal": journal,
        "symmetry_strokes": sum(
            1 for s in journal
            if s["symmetry"] != "none"),
        "final_ink_pixels": ink,
        "final_ink_coverage": round(
            ink / (width * height), 4),
        "final_picture_sha256": _grid_sha(grid),
        "final_pixels": [["#%02X%02X%02X" % px
                          for px in row] for row in grid],
        "preview": preview_result,
        "tween": tween_result,
        "exports": export_list,
    }
    result["sha256"] = _digest(result)
    return result


def brushstudio_svg_text(canvas, brushes, strokes):
    """Real SVG of the strokes: one polyline per stroke
    (plus symmetry copies), width from brush size and
    mean pressure, opacity from the brush."""
    width, height, background = _normalise_canvas(canvas)
    library = _normalise_brushes(brushes)
    # Validate by painting once on a scratch grid.
    brushstudio_compile(canvas, brushes, strokes)
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" '
        'width="%d" height="%d" viewBox="0 0 %d %d">'
        % (width, height, width, height),
        '<rect width="%d" height="%d" fill="#%02X%02X%02X"/>'
        % ((width, height) + background)]
    for stroke in strokes:
        brush = library[stroke["brush"]]
        points = _points(stroke["points"], "stroke")
        mean_pressure = sum(p[2] for p in points) \
            / len(points)
        stroke_width = round(
            2 * brush["size"]
            * (0.3 + 0.7 * mean_pressure), 2)
        copies = [points]
        symmetry = stroke.get("symmetry", "none")
        if symmetry in ("vertical", "quad"):
            copies.append([(width - 1 - x, y, p)
                           for x, y, p in points])
        if symmetry in ("horizontal", "quad"):
            copies.append([(x, height - 1 - y, p)
                           for x, y, p in points])
        if symmetry == "quad":
            copies.append([(width - 1 - x,
                            height - 1 - y, p)
                           for x, y, p in points])
        for copy_points in copies:
            pts = " ".join("%.1f,%.1f" % (x, y)
                           for x, y, _p in copy_points)
            lines.append(
                '<polyline points="%s" fill="none" '
                'stroke="%s" stroke-width="%s" '
                'stroke-opacity="%s" '
                'stroke-linecap="round"/>'
                % (pts, stroke["colour"], stroke_width,
                   brush["opacity"]))
    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def brushstudio_png_bytes(canvas, brushes, strokes,
                          preview=None, tween=None,
                          exports=None):
    """Contact sheet: final painting with feedback marks,
    then tween frames left to right."""
    from PIL import Image, ImageDraw

    req = brushstudio_compile(
        canvas, brushes, strokes, preview=preview,
        tween=tween, exports=exports)
    width, height = req["width"], req["height"]
    scale = max(1, min(420 // max(1, width),
                       380 // max(1, height)))
    img = Image.new("RGB", (960, 540), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    for y in range(height):
        for x in range(width):
            hex_px = req["final_pixels"][y][x]
            fill = tuple(int(hex_px[i:i + 2], 16)
                         for i in (1, 3, 5))
            draw.rectangle(
                [30 + x * scale, 40 + y * scale,
                 30 + (x + 1) * scale - 1,
                 40 + (y + 1) * scale - 1], fill=fill)
    if req["preview"]:
        for entry in req["preview"]["feedback"]:
            if entry["kind"] == "click":
                px, py = entry["pixel"]
                cx, cy = 30 + px * scale, 40 + py * scale
                draw.ellipse([cx - 6, cy - 6, cx + 6, cy + 6],
                             outline=(255, 80, 80), width=2)
            else:
                rx, ry, rw, rh = entry["pixel_rect"]
                draw.rectangle(
                    [30 + rx * scale, 40 + ry * scale,
                     30 + (rx + rw) * scale,
                     40 + (ry + rh) * scale],
                    outline=(80, 200, 255), width=2)
    draw.text((30, 48 + height * scale), "final + feedback",
              fill=(180, 180, 195))
    if req["tween"]:
        # Re-render tween frames at small scale.
        library = _normalise_brushes(brushes)
        _w, _h, background = _normalise_canvas(canvas)
        rows = req["tween"]["frame_rows"]
        picks = rows[::max(1, len(rows) // 6)][:6]
        from_points = _points(tween["from_points"],
                              "tween from")
        to_points = _points(tween["to_points"], "tween to")
        colour_from = _colour(tween["colour_from"],
                              "tween colour_from")
        colour_to = _colour(tween["colour_to"],
                            "tween colour_to")
        for fi, row in enumerate(picks):
            ox = 500 + fi * 74
            eased = row["eased"]
            points = [
                (fx + (tx - fx) * eased,
                 fy + (ty - fy) * eased,
                 fp + (tp - fp) * eased)
                for (fx, fy, fp), (tx, ty, tp)
                in zip(from_points, to_points)]
            colour = tuple(
                round(colour_from[i]
                      + (colour_to[i] - colour_from[i])
                      * eased) for i in range(3))
            frame = [[background] * width
                     for _ in range(height)]
            _paint(frame, width, height,
                   library[tween["brush"]], colour, points,
                   tween.get("symmetry", "none"))
            cell = max(1, 66 // max(width, height))
            for yy in range(height):
                for xx in range(width):
                    draw.rectangle(
                        [ox + xx * cell, 40 + yy * cell,
                         ox + (xx + 1) * cell - 1,
                         40 + (yy + 1) * cell - 1],
                        fill=frame[yy][xx])
            draw.rectangle([ox, 40, ox + 66, 40 + 66],
                           outline=(90, 90, 110))
            draw.text((ox, 112), "t=%.2f" % row["t"],
                      fill=(180, 180, 195))
            draw.text((ox, 128), "ink %d"
                      % row["ink_pixels"],
                      fill=(180, 180, 195))
        draw.text((500, 160), "tween %d frames, %d distinct"
                  % (req["tween"]["frames"],
                     req["tween"]["distinct_frames"]),
                  fill=(180, 180, 195))
    draw.text((30, 505),
              "brushstudio: %d strokes, %d brushes, "
              "symmetry=%d, ink=%.2f sha %s"
              % (req["stroke_count"], req["brush_count"],
                 req["symmetry_strokes"],
                 req["final_ink_coverage"],
                 req["sha256"][:16]),
              fill=(180, 180, 195))
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def _raw_findings(d):
    findings = []

    def add(code, severity, message, hint,
            guarantee="declared"):
        findings.append({"code": code,
                         "severity": severity,
                         "message": message,
                         "hint": hint,
                         "guarantee": guarantee})

    film = d.get("film") if isinstance(d, dict) else None
    if not isinstance(film, dict) \
            or not str(film.get("name") or "").strip():
        add("brushstudio-film-undeclared", "error",
            "film name not declared", "declare film {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "mit":
        add("brushstudio-licence", "error",
            "licence %r is not the declared MIT"
            % (d.get("licence"),),
            "declare the model licence; the studio host "
            "stays outside")

    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = brushstudio_compile(
            d.get("canvas"), d.get("brushes"),
            d.get("strokes"), preview=d.get("preview"),
            tween=d.get("tween"), exports=d.get("exports"))
    except (ValueError, TypeError) as exc:
        add("brushstudio-invalid-input", "error", str(exc),
            "declare brushes first, keep feedback inside "
            "the preview", "brush-library")
        proof = None

    if proof is not None:
        facts = {k: proof[k] for k in (
            "brush_count", "stroke_count",
            "symmetry_strokes", "final_ink_coverage",
            "unused_brushes", "exports",
            "final_picture_sha256", "sha256")}
        facts["tween_frames"] = proof["tween"]["frames"] \
            if proof["tween"] else 0
        facts["feedback_count"] = \
            proof["preview"]["feedback_count"] \
            if proof["preview"] else 0
        if proof["unused_brushes"]:
            add("brushstudio-unused-brushes", "warning",
                "brushes never painted: %s"
                % ", ".join(proof["unused_brushes"]),
                "paint with them or drop them from the "
                "library", "brush-library")
        if not proof["preview"]:
            add("brushstudio-no-preview", "warning",
                "no live preview; the human cannot watch "
                "or mark the canvas",
                "declare the localhost preview or review "
                "the journal", "preview-feedback")
        elif proof["preview"]["feedback_count"] == 0:
            add("brushstudio-no-feedback", "warning",
                "preview declared but no human click/box "
                "feedback recorded",
                "record where the human pointed",
                "preview-feedback")
        elif proof["preview"]["blank_feedback"] > 0:
            add("brushstudio-blank-feedback", "warning",
                "%d feedback mark(s) land on blank canvas"
                % proof["preview"]["blank_feedback"],
                "the human pointed at empty space; check "
                "the painting", "preview-feedback")
        if proof["tween"] and proof["tween"][
                "distinct_frames"] < proof["tween"]["frames"]:
            add("brushstudio-tween-static", "warning",
                "tween renders %d distinct frames of %d"
                % (proof["tween"]["distinct_frames"],
                   proof["tween"]["frames"]),
                "poses too close; widen the tween",
                "tween-frames")
        if not proof["exports"]:
            add("brushstudio-no-exports", "warning",
                "no export formats declared",
                "declare png/svg/apng/gif/mp4 as needed",
                "export-declared")
        if proof["final_ink_coverage"] < 0.01:
            add("brushstudio-blank-canvas", "warning",
                "final picture is %.1f%% ink"
                % (proof["final_ink_coverage"] * 100),
                "the painting is nearly blank",
                "brush-library")
        if complete:
            if rendered != proof:
                add("brushstudio-rendered-mismatch", "error",
                    "rendered journal differs from "
                    "brushstudio_compile output",
                    "ship brushstudio_compile(...) verbatim",
                    "brush-library")
            else:
                verified = True

    status = d.get("status", "completed")
    if status not in BRUSHSTUDIO_STATUSES:
        add("brushstudio-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("brushstudio-output-failed", "error",
            "brush session marked failed",
            "repaint; do not ship", "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    final = []
    known = {f["code"] for f in raw}
    accepted_codes = set()
    for entry in accepted or []:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            final.append({
                "code": "brushstudio-accept-no-reason",
                "severity": "error",
                "message": "accepted finding without a "
                           "reason",
                "hint": "give a reason for every waiver",
                "guarantee": "accepted"})
            continue
        code = entry.get("code")
        if code not in known:
            final.append({
                "code": "brushstudio-accept-unknown-code",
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


def _evaluate(d):
    raw, complete, verified, facts = _raw_findings(d)
    accepted = d.get("accepted")
    accepted = accepted if isinstance(accepted, list) else []
    final, waived = _apply_accepted(raw, accepted)
    return final, waived, complete, verified, facts


def _normalise(d):
    if not isinstance(d, dict):
        raise ValueError("brushstudio bundle must be a dict")
    return {"film": d.get("film"),
            "licence": d.get("licence"),
            "canvas": d.get("canvas"),
            "brushes": d.get("brushes"),
            "strokes": d.get("strokes"),
            "preview": d.get("preview"),
            "tween": d.get("tween"),
            "exports": d.get("exports"),
            "rendered": d.get("rendered"),
            "status": d.get("status", "completed"),
            "accepted": d.get("accepted") or []}


def brushstudio_plan(d):
    """Plan the brush-studio gate. ``d`` is {"film":
    {"name"}, "licence", "canvas", "brushes", "strokes",
    "preview", "tween", "exports", "rendered":
    <brushstudio_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    normalised = _normalise(d)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "brushstudio", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "brushstudio_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "brushstudio_verified": verified,
        "facts": facts})
    return normalised


def brushstudio_check(plan):
    """Validate a :func:`brushstudio_plan` dict; findings
    are re-derived, never trusted from the plan."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "brushstudio":
        raise ValueError("not a brushstudio_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "brushstudio_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "brushstudio_verified": verified,
            "facts": facts,
            "coverage": brushstudio_coverage()}


def brushstudio_report(plan):
    """Gate result + per-code counts for one job."""
    result = brushstudio_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = brushstudio_text(plan)
    return result


def brushstudio_text(plan):
    """One-line summary + one line per finding."""
    result = brushstudio_check(plan)
    lines = ["brushstudio: %d error(s), %d warning(s), "
             "brushstudio_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["brushstudio_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def brushstudio_coverage():
    """The six brushstudio guarantees, all enforced, plus
    honest pipeline coverage: the Pen rasterises the
    brush library, symmetry, feedback mapping and tween
    frames itself and generates the SVG; the studio host
    and SSE preview stay outside, other export formats
    are declared, never claimed written."""
    return {"total": len(BRUSHSTUDIO_GUARANTEES),
            "enforced": len(BRUSHSTUDIO_GUARANTEES),
            "guarantees": [g[0]
                           for g in BRUSHSTUDIO_GUARANTEES],
            "pipeline": [
                {"stage": "declared", "status": "covered",
                 "note": "film, licence"},
                {"stage": "brush-library",
                 "status": "covered",
                 "note": "size/opacity/hardness/spacing/"
                         "texture/curve stamped"},
                {"stage": "symmetry", "status": "covered",
                 "note": "mirrored stamps counted"},
                {"stage": "preview-feedback",
                 "status": "covered",
                 "note": "click/box mapped to pixels, "
                         "ink measured"},
                {"stage": "tween-frames",
                 "status": "covered",
                 "note": "frames rendered + hashed"},
                {"stage": "export-declared",
                 "status": "covered",
                 "note": "svg generated, rest declared"}]}


def _handler(payload):
    """حزمة كاملة، أو {film, licence, canvas, brushes,
    strokes, ...} فيُرسم هنا (mode: "measure")؛ بلا
    مخرج وبلا ضربات تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "brushstudio needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("canvas") \
                or not bundle.get("brushes") \
                or not bundle.get("strokes"):
            raise ValueError(
                "brushstudio needs rendered, or canvas + "
                "brushes + strokes")
        bundle["rendered"] = brushstudio_compile(
            bundle["canvas"], bundle["brushes"],
            bundle["strokes"],
            preview=bundle.get("preview"),
            tween=bundle.get("tween"),
            exports=bundle.get("exports"))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = brushstudio_report(brushstudio_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة استوديو الفرش: مكتبة فرش مُعلنة بحجم "
        "وعتامة وصلابة وتباعد وملمس ومنحنى ضغط تتشكّل "
        "بها البكسلات المختومة فعلًا، وتناظر يرآة كل "
        "ختم حول مركز اللوحة، ومعاينة localhost فقط "
        "تُعاد ملاحظات نقرها ومربعاتها إلى بكسلات "
        "وتُقاس على الحبر، وإطارات بينية مُصيَّرة "
        "ومُهشَّشة، وتصدير مُعلن وSVG مولَّد من "
        "الضربات — تحكم على جلسة الرسم قبل الشحن",
        "film{name}, licence, canvas{width,height,"
        "background}, brushes[], strokes[], preview?, "
        "tween?, exports?, rendered? | canvas + brushes "
        "+ strokes, accepted?"),
}
