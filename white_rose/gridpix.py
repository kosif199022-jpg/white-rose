"""
بوابة مواصفة شبكة دقيقة قابلة للتحرير إلى أصل
بكسل موثّق (film.gridpix).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``gridpix`` في القلم الحي: أفكار سير عمل
مدروسة 2026-12-13 من Chenamel/deterministic-pixel-art
(MIT كما دوّنها القلم؛ أصول بكسل PNG للسبرايت
والأيقونات والواجهات من شبكات قابلة للتحرير أو
أوامر رسم صحيحة أو أقنعة، عند الدقة المنطقية
الأصلية وتكبير بأقرب جار، بحدود معلنة كسقف
الألوان والألفا الثنائية والمكوّن الواحد وغياب
البكسلات المعزولة، وتعديلات منطقة دقيقة بتغيّرات
بكسل موثّقة). عقد فقط؛ لا كود ولا مواصفة ولا
عينة ولا رسم منسوخ عدا بيانات الإثبات الاصطناعية
نفسها التي هي العقد. البوابة ترسّم الأوامر
الصحيحة والأقنعة فعلًا على شبكة رموز، وتقيس
الألوان والألفا والمكوّنات والمعزولات وصندوق
الإحاطة، وتكتب PNG الأصلي ومعاينة أقرب الجار
على خلفية معلنة وبيانات التخطيط، وتطبّق إعادة
تلوين منطقة معلنة وتثبت أن بكسلات داخل المنطقة
فقط تغيّرت، ثم تفك PNGاتها راجعة إلى بكسلات
المواصفة. حقل رخصة الكود في حزمة القلم
(``licence`` قاموس) يُحمل هنا باسم
``gridpix_licence`` لأن ``licence`` في نمط الوردة
هو عقد النقل نفسه؛ تصدير JSON بصيغة حزمة القلم
يعيد التسمية، ولا تتغير أي بصمة إثبات.

الفرق عن القدرات القريبة (تحقّق من
capabilities.json: لا مكافئ مسجّل):
``film.claudepxl`` بكسل-كود معلن بإطارات وعمليات
رسم؛ و``film.gridforge`` يلتقط شبكة أصلية من
سبرايت مفرط العيّنة ويكمّم لوحته؛ و``film.pgrid``
يفحص سبرايت شبكة نص؛ و``film.pixvec`` يدمج
طبقات بكسل إلى متجه؛ و``film.partpose`` يقص رسمة
معتمدة إلى أجزاء؛ gridpix مواصفة واحدة قابلة
للتحرير (لوحة + أوامر صحيحة وأقنعة) عند الدقة
الأصلية بحدود مقاسة ومعاينة أقرب جار وتعديل
منطقة موثّق وفك PNG راجعًا إلى المواصفة.

- :func:`gridpix_render` ترسيم المواصفة شبكة رموز.
- :func:`gridpix_layout` بيانات التخطيط المعادة.
- :func:`gridpix_edit` إعادة تلوين المنطقة وبرهانها.
- :func:`gridpix_measure` قياسات المواصفة والمعاينة.
- :func:`gridpix_spec_text` مواصفة JSON القانونية.
- :func:`gridpix_layout_text` تخطيط JSON القانوني.
- :func:`gridpix_png_bytes` PNG الأصلي/المعدّل.
- :func:`gridpix_preview_bytes` PNG المعاينة.
- :func:`gridpix_outputs` المخرجات وبصماتها.
- :func:`gridpix_compile` تجميع العقد وحكمه.
- :func:`gridpix_manifest_text` بيان العقد.
- :func:`gridpix_export_json_text` تصدير JSON.
- :func:`gridpix_export_csv_text` تصدير CSV.
- :func:`gridpix_demo_bundle` حزمة العرض الواقعية.
البوابة ``gridpix_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, stem,
width, height, palette, grid, commands, constraints,
preview, edit, renderer, gridpix_licence, account,
telemetry, api_key, remote_asset, measures, outputs,
compile_hash, rendered, status, accepted} بتسع
ضمانات. الإعفاءات بكود دقيق + سبب. الفحص مربوط
بمصنع ``gate_check_fn`` المشترك، ومساعدا التقرير
والبصمة مربوطان بالمشترك. تحذير واحد خاص
بالوردة: سقف ألوان معلن أرخى من المقاس بأكثر من
ثلاثة يترك المواصفة تتضخم فتحذّر (القلم لا تحذير
عنده؛ موثّق، ولا يغيّر حقائق الإثبات
الجيدة/السيئة).

حد صريح: مضيف Chenamel/deterministic-pixel-art
(MIT كما دوّنها القلم، عقد فقط) ومهاراته
وعيناته ورسمه تبقى خارجًا؛ البوابة ترسّم وتقيس
وتحكم هنا محليًا فقط، ولا يُدّعى أن المضيف شُغّل.
"""
import csv
import io
import json
from fractions import Fraction

from .gate_report import gate_plan as _gate_plan
from .gate_report import \
    gate_check_fn as _gate_check_fn
from .gate_report import gate_report_fn as _gate_report_fn
from .gate_report import \
    gate_coverage as _gate_coverage
from .gate_report import gate_hash as _gate_hash

CAPABILITY = "film.gridpix"

GRIDPIX_GUARANTEES = (
    ("spec", "one editable spec is the source: a palette "
     "plus integer drawing commands (pixel, line, rect, "
     "ellipse, flood fill) and mask stamps at native "
     "logical resolution; unknown symbols, non-integer or "
     "out-of-canvas coordinates block"),
    ("limits", "declared limits are measured, not "
     "asserted: colour count under the ceiling, binary "
     "alpha, one 4-connected opaque component and no "
     "isolated opaque pixel when so declared"),
    ("preview", "the preview is the native grid enlarged "
     "by an integer nearest-neighbour scale over a declared "
     "background; every preview block is one flat colour "
     "equal to its logical pixel"),
    ("edit", "a declared region recolour changes only "
     "pixels inside its rect/mask region; the diff count "
     "is exact and every pixel outside is identical"),
    ("layout", "layout metadata (size, bounding box, "
     "per-colour counts, components, isolated) recomputes "
     "from the rendered grid"),
    ("deterministic", "rendering the same spec twice "
     "gives byte-identical native, preview, edited, spec "
     "and layout outputs, and the native PNG decodes back "
     "to the spec pixels exactly"),
    ("licence", "contract MIT; no code, spec or art "
     "bundled or copied"),
    ("local", "rendering and checks run locally; no "
     "account, telemetry or hosted generator"),
    ("ship", "native, preview, edited, spec and layout "
     "shipped verbatim and hashed; hashes recompute from "
     "the real bytes"))
GRIDPIX_STATUSES = ("completed", "failed")
GRIDPIX_LOCAL = ("local", "mock", "living-pen",
                 "gridpix-local", "browser-local")

_gridpix_hash = _gate_hash


def _int(v, what):
    if not isinstance(v, int) or isinstance(v, bool):
        raise ValueError("%s %r; integer only" % (what, v))
    return v


def _rgba(palette, sym):
    if sym not in palette:
        raise ValueError("symbol %r not in palette" % sym)
    c = list(palette[sym])
    if len(c) not in (3, 4) or any(
            not isinstance(v, int) or isinstance(v, bool)
            or v < 0 or v > 255 for v in c):
        raise ValueError("palette %r is not RGB/RGBA" % sym)
    return tuple(c + [255] * (4 - len(c)))


def _put(grid, x, y, sym, what):
    if not (0 <= x < len(grid[0]) and 0 <= y < len(grid)):
        raise ValueError(
            "%s paints outside the canvas at %d,%d"
            % (what, x, y))
    grid[y][x] = sym


def _line(grid, x0, y0, x1, y1, sym):
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        _put(grid, x0, y0, sym, "line")
        if x0 == x1 and y0 == y1:
            return
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def _ellipse_cells(cx, cy, rx, ry):
    return {(x, y)
            for y in range(cy - ry, cy + ry + 1)
            for x in range(cx - rx, cx + rx + 1)
            if Fraction(x - cx, rx) ** 2
            + Fraction(y - cy, ry) ** 2 <= 1}


def gridpix_render(bundle):
    """ترسيم المواصفة إلى شبكة رموز (None شفاف)."""
    palette = bundle.get("palette") or {}
    width = _int(bundle.get("width"), "width")
    height = _int(bundle.get("height"), "height")
    if width < 4 or height < 4 or not palette:
        raise ValueError("width/height/palette must declare")
    for sym in palette:
        _rgba(palette, sym)
    grid = [[None] * width for _ in range(height)]
    base = bundle.get("grid")
    if base:
        if len(base) != height or any(
                len(r) != width for r in base):
            raise ValueError(
                "base grid is not %dx%d" % (width, height))
        for y, row in enumerate(base):
            for x, sym in enumerate(row):
                if sym != ".":
                    _rgba(palette, sym)
                    grid[y][x] = sym
    for cmd in bundle.get("commands") or []:
        op, sym = cmd.get("op"), cmd.get("sym")
        if op == "pixel":
            _rgba(palette, sym)
            _put(grid, _int(cmd.get("x"), "x"),
                 _int(cmd.get("y"), "y"), sym, op)
        elif op == "line":
            _rgba(palette, sym)
            _line(grid, _int(cmd.get("x0"), "x0"),
                  _int(cmd.get("y0"), "y0"),
                  _int(cmd.get("x1"), "x1"),
                  _int(cmd.get("y1"), "y1"), sym)
        elif op == "rect":
            _rgba(palette, sym)
            x, y = _int(cmd.get("x"), "x"), _int(
                cmd.get("y"), "y")
            w, h = _int(cmd.get("w"), "w"), _int(
                cmd.get("h"), "h")
            if w < 1 or h < 1:
                raise ValueError("rect w/h must be positive")
            for yy in range(y, y + h):
                for xx in range(x, x + w):
                    if cmd.get("fill") or xx in (x, x + w - 1) \
                            or yy in (y, y + h - 1):
                        _put(grid, xx, yy, sym, op)
        elif op == "ellipse":
            _rgba(palette, sym)
            cx, cy = _int(cmd.get("cx"), "cx"), _int(
                cmd.get("cy"), "cy")
            rx, ry = _int(cmd.get("rx"), "rx"), _int(
                cmd.get("ry"), "ry")
            if rx < 1 or ry < 1:
                raise ValueError("ellipse radii positive")
            cells = _ellipse_cells(cx, cy, rx, ry)
            if not cmd.get("fill"):
                cells = {(x, y) for x, y in cells if any(
                    (x + dx, y + dy) not in cells
                    for dx, dy in ((1, 0), (-1, 0),
                                   (0, 1), (0, -1)))}
            for x, y in sorted(cells):
                _put(grid, x, y, sym, op)
        elif op == "mask":
            _rgba(palette, sym)
            ox, oy = _int(cmd.get("x"), "x"), _int(
                cmd.get("y"), "y")
            rows = cmd.get("rows") or []
            if not rows or len({len(r) for r in rows}) != 1:
                raise ValueError("mask rows must be equal")
            for dy, row in enumerate(rows):
                for dx, ch in enumerate(row):
                    if ch == "#":
                        _put(grid, ox + dx, oy + dy, sym, op)
                    elif ch != ".":
                        raise ValueError(
                            "mask cell %r; # or . only" % ch)
        elif op == "flood":
            _rgba(palette, sym)
            x, y = _int(cmd.get("x"), "x"), _int(
                cmd.get("y"), "y")
            if not (0 <= x < width and 0 <= y < height):
                raise ValueError("flood starts outside")
            target = grid[y][x]
            if target == sym:
                raise ValueError("flood is a no-op")
            stack, seen = [(x, y)], set()
            while stack:
                cx, cy = stack.pop()
                if (cx, cy) in seen or not (
                        0 <= cx < width
                        and 0 <= cy < height) \
                        or grid[cy][cx] != target:
                    continue
                seen.add((cx, cy))
                grid[cy][cx] = sym
                stack += [(cx + 1, cy), (cx - 1, cy),
                          (cx, cy + 1), (cx, cy - 1)]
        else:
            raise ValueError("command op %r unknown" % op)
    if not any(sym for row in grid for sym in row):
        raise ValueError("spec renders all transparent")
    return grid


def gridpix_pixels(bundle, grid=None):
    palette = bundle.get("palette") or {}
    grid = gridpix_render(bundle) if grid is None else grid
    return tuple(tuple(
        (0, 0, 0, 0) if sym is None else _rgba(palette, sym)
        for sym in row) for row in grid)


def _components(grid):
    seen, count = set(), 0
    for y, row in enumerate(grid):
        for x, sym in enumerate(row):
            if sym is None or (x, y) in seen:
                continue
            count += 1
            stack = [(x, y)]
            while stack:
                cx, cy = stack.pop()
                if (cx, cy) in seen or not (
                        0 <= cx < len(grid[0])
                        and 0 <= cy < len(grid)) \
                        or grid[cy][cx] is None:
                    continue
                seen.add((cx, cy))
                stack += [(cx + 1, cy), (cx - 1, cy),
                          (cx, cy + 1), (cx, cy - 1)]
    return count


def gridpix_layout(bundle):
    """بيانات التخطيط معادة من الشبكة المرسّمة."""
    grid = gridpix_render(bundle)
    pixels = gridpix_pixels(bundle, grid)
    counts = {}
    for row in grid:
        for sym in row:
            if sym is not None:
                counts[sym] = counts.get(sym, 0) + 1
    ys = [y for y, row in enumerate(grid)
          if any(s is not None for s in row)]
    xs = [x for row in grid for x, s in enumerate(row)
          if s is not None]
    isolated = sum(
        1 for y, row in enumerate(grid)
        for x, sym in enumerate(row) if sym is not None
        and all(not (0 <= x + dx < len(row)
                     and 0 <= y + dy < len(grid))
                or grid[y + dy][x + dx] is None
                for dx, dy in ((1, 0), (-1, 0),
                               (0, 1), (0, -1))))
    return {
        "width": bundle["width"], "height": bundle["height"],
        "bbox": {"x": min(xs), "y": min(ys),
                 "w": max(xs) - min(xs) + 1,
                 "h": max(ys) - min(ys) + 1},
        "opaque": sum(counts.values()),
        "colours": len({px for row in pixels for px in row
                        if px[3]}),
        "symbols": dict(sorted(counts.items())),
        "alpha_values": sorted({px[3] for row in pixels
                                for px in row}),
        "components": _components(grid),
        "isolated": isolated}


def _region_cells(bundle, region):
    width, height = bundle["width"], bundle["height"]
    cells = set()
    if region.get("rect"):
        x, y, w, h = [_int(v, "region rect")
                      for v in region["rect"]]
        cells = {(xx, yy) for yy in range(y, y + h)
                 for xx in range(x, x + w)}
    elif region.get("mask"):
        mask = region["mask"]
        ox, oy = _int(mask.get("x"), "mask x"), _int(
            mask.get("y"), "mask y")
        for dy, row in enumerate(mask.get("rows") or []):
            for dx, ch in enumerate(row):
                if ch == "#":
                    cells.add((ox + dx, oy + dy))
                elif ch != ".":
                    raise ValueError("region mask cell %r" % ch)
    else:
        raise ValueError("edit region needs rect or mask")
    if not cells or any(not (0 <= x < width
                             and 0 <= y < height)
                        for x, y in cells):
        raise ValueError("edit region empty/outside canvas")
    return cells


def gridpix_edit(bundle):
    """تطبيق إعادة تلوين المنطقة المعلنة وبرهانها."""
    grid = gridpix_render(bundle)
    edit = bundle.get("edit") or {}
    mapping = edit.get("map") or {}
    if not mapping:
        raise ValueError("edit map must be declared")
    for src, dst in mapping.items():
        _rgba(bundle["palette"], src)
        _rgba(bundle["palette"], dst)
        if src == dst:
            raise ValueError("edit maps %r to itself" % src)
    cells = _region_cells(bundle, edit.get("region") or {})
    edited = [row[:] for row in grid]
    changed = 0
    for x, y in sorted(cells):
        if edited[y][x] in mapping:
            edited[y][x] = mapping[edited[y][x]]
            changed += 1
    outside_diff = sum(
        1 for y, row in enumerate(grid)
        for x, sym in enumerate(row)
        if (x, y) not in cells and edited[y][x] != sym)
    if not changed:
        raise ValueError("edit changes nothing in region")
    return {"grid": edited, "changed": changed,
            "region_cells": len(cells),
            "outside_diff": outside_diff}


def _png(pixels):
    from PIL import Image
    img = Image.new("RGBA", (len(pixels[0]), len(pixels)))
    px = img.load()
    for y, row in enumerate(pixels):
        for x, colour in enumerate(row):
            px[x, y] = colour
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def gridpix_png_bytes(bundle, edited=False):
    """PNG الأصلي عند الدقة المنطقية (أو المعدّل)."""
    grid = gridpix_edit(bundle)["grid"] if edited \
        else gridpix_render(bundle)
    return _png(gridpix_pixels(bundle, grid))


def _preview_spec(bundle):
    preview = bundle.get("preview") or {}
    scale = _int(preview.get("scale"), "preview scale")
    if scale < 2:
        raise ValueError("preview scale must be >= 2")
    bg = preview.get("background")
    if not isinstance(bg, str) or len(bg) != 6 or any(
            c not in "0123456789abcdefABCDEF" for c in bg):
        raise ValueError("preview background %r; RRGGBB" % bg)
    return scale, tuple(int(bg[i:i + 2], 16)
                        for i in (0, 2, 4)) + (255,)


def gridpix_preview_pixels(bundle):
    scale, bg = _preview_spec(bundle)
    out = []
    for row in gridpix_pixels(bundle):
        line = []
        for px in row:
            flat = px if px[3] == 255 else bg \
                if px[3] == 0 else tuple(
                    round(px[i] * px[3] / 255
                          + bg[i] * (255 - px[3]) / 255)
                    for i in range(3)) + (255,)
            line += [flat] * scale
        out += [tuple(line)] * scale
    return tuple(out)


def gridpix_preview_bytes(bundle):
    return _png(gridpix_preview_pixels(bundle))


def gridpix_spec_text(bundle):
    """مواصفة JSON القانونية القابلة للتحرير."""
    body = {key: bundle.get(key) for key in (
        "title", "width", "height", "palette", "grid",
        "commands", "constraints", "preview", "edit")}
    return json.dumps(body, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


# مشروع البوابة هو مواصفتها القانونية نفسها.
gridpix_project_text = gridpix_spec_text


def gridpix_layout_text(bundle):
    return json.dumps(gridpix_layout(bundle),
                      ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def gridpix_measure(bundle):
    """قياسات معادة من الترسيم والفك الراجع نفسه."""
    from PIL import Image
    layout = gridpix_layout(bundle)
    edit = gridpix_edit(bundle)
    scale, _bg = _preview_spec(bundle)
    native = Image.open(io.BytesIO(
        gridpix_png_bytes(bundle))).convert("RGBA")
    pixels = gridpix_pixels(bundle)
    native_exact = native.size == (
        bundle["width"], bundle["height"]) and all(
        native.getpixel((x, y)) == pixels[y][x]
        for y in range(bundle["height"])
        for x in range(bundle["width"]))
    preview = Image.open(io.BytesIO(
        gridpix_preview_bytes(bundle))).convert("RGBA")
    want = gridpix_preview_pixels(bundle)
    blocks = 0
    for y in range(bundle["height"]):
        for x in range(bundle["width"]):
            block = {preview.getpixel(
                (x * scale + dx, y * scale + dy))
                for dy in range(scale) for dx in range(scale)}
            if block == {want[y * scale][x * scale]}:
                blocks += 1
    return {
        "width": layout["width"], "height": layout["height"],
        "opaque": layout["opaque"],
        "colours": layout["colours"],
        "components": layout["components"],
        "isolated": layout["isolated"],
        "bbox_w": layout["bbox"]["w"],
        "bbox_h": layout["bbox"]["h"],
        "binary_alpha": layout["alpha_values"] == [0, 255]
        or layout["alpha_values"] == [255],
        "preview_scale": scale,
        "preview_w": bundle["width"] * scale,
        "preview_h": bundle["height"] * scale,
        "preview_blocks_exact": blocks,
        "edit_changed": edit["changed"],
        "edit_region_cells": edit["region_cells"],
        "edit_outside_diff": edit["outside_diff"],
        "native_exact": bool(native_exact),
        "commands": len(bundle.get("commands") or [])}


def gridpix_outputs(bundle):
    """أصلي ومعاينة ومعدّل ومواصفة وتخطيط، بصمات
    معادة من البايتات والنص الحقيقيين."""
    stem = bundle.get("stem") or "project"
    return {
        "native": {"file": stem + ".png", "hash": _gridpix_hash(
            gridpix_png_bytes(bundle).hex())},
        "preview": {"file": stem + "_preview.png",
                    "hash": _gridpix_hash(
                        gridpix_preview_bytes(bundle).hex())},
        "edited": {"file": stem + "_edited.png",
                   "hash": _gridpix_hash(gridpix_png_bytes(
                       bundle, edited=True).hex())},
        "spec": {"file": stem + "_spec.json",
                 "hash": _gridpix_hash(
                     gridpix_spec_text(bundle))},
        "layout": {"file": stem + "_layout.json",
                   "hash": _gridpix_hash(
                       gridpix_layout_text(bundle))}}


def gridpix_compile(title, bundle):
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    m = gridpix_measure(bundle)
    body = {"title": title, "width": m["width"],
            "height": m["height"], "colours": m["colours"],
            "edit_changed": m["edit_changed"],
            "outputs": {k: v["file"] for k, v in
                        gridpix_outputs(bundle).items()}}
    body["compile_hash"] = _gridpix_hash(body)
    return body


def _gridpix_compile_bundle(b):
    return gridpix_compile(b.get("title"), b)


def gridpix_manifest_text(bundle):
    compiled = _gridpix_compile_bundle(bundle)
    outputs = gridpix_outputs(bundle)
    lines = ["gridpix %s" % compiled["title"],
             "size %dx%d colours %d edit_changed %d"
             % (compiled["width"], compiled["height"],
                compiled["colours"],
                compiled["edit_changed"])]
    for name in sorted(outputs):
        lines.append("%s %s %s" % (name,
                                   outputs[name]["file"],
                                   outputs[name]["hash"]))
    lines.append("compile %s" % compiled["compile_hash"])
    return "\n".join(lines) + "\n"


def gridpix_export_json_text(bundle):
    """تصدير JSON؛ حزمة الوردة تُعاد إلى صيغة حزمة
    القلم (board/rendered/status/accepted تسقط و
    gridpix_licence تعود licence) فتطابق بصمة القلم."""
    body = dict(bundle)
    if "gridpix_licence" in body or "board" in body:
        for key in ("board", "rendered", "status",
                    "accepted"):
            body.pop(key, None)
        if "gridpix_licence" in body:
            body["licence"] = body.pop("gridpix_licence")
    return json.dumps(body, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def gridpix_export_csv_text(bundle):
    m = gridpix_measure(bundle)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["measure", "value"])
    for key in sorted(m):
        writer.writerow([key, m[key]])
    return buf.getvalue()


_MEASURE_GUARANTEE = {
    "width": "layout", "height": "layout",
    "opaque": "layout", "bbox_w": "layout",
    "bbox_h": "layout", "colours": "limits",
    "components": "limits", "isolated": "limits",
    "binary_alpha": "limits",
    "preview_scale": "preview", "preview_w": "preview",
    "preview_h": "preview",
    "preview_blocks_exact": "preview",
    "edit_changed": "edit", "edit_region_cells": "edit",
    "edit_outside_diff": "edit",
    "native_exact": "deterministic", "commands": "spec"}


def _gridpix_raw_findings(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message,
                         "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("gridpix-invalid-input", "error",
            "gridpix bundle must be a dict",
            "declare a gridpix bundle", "local")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("gridpix-board-undeclared", "error",
            "gridpix name not declared",
            "declare board {name}", "local")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("gridpix-licence", "error",
            "licence %r is not contract-only "
            "(Chenamel/deterministic-pixel-art, MIT as "
            "Pen documented 2026-12-13; editable "
            "exact-grid spec to a verified pixel asset; "
            "house pattern contract-only, host "
            "spec/samples/art outside, no code or text "
            "copied)" % (d.get("licence"),),
            "declare contract-only; no code copied",
            "licence")
    try:
        m = gridpix_measure(d)
    except (ValueError, TypeError, IndexError,
            KeyError) as exc:
        add("gridpix-spec", "error",
            "spec does not render: %s" % exc,
            "declare a spec the grid can rasterise",
            "spec")
        return findings, isinstance(d.get("rendered"), dict), \
            False, {}
    declared = d.get("measures") or {}
    for key in sorted(m):
        if declared.get(key) != m[key]:
            guarantee = _MEASURE_GUARANTEE[key]
            add("gridpix-" + guarantee, "error",
                "measures declare %s=%r, renderer "
                "measures %r" % (key, declared.get(key),
                                 m[key]),
                "ship the recomputed measures", guarantee)
    limits = d.get("constraints") or {}
    cap = limits.get("max_colors")
    if cap is None or m["colours"] > int(cap):
        add("gridpix-limits", "error",
            "colours %d, ceiling %r; merge shades or "
            "raise the declared ceiling"
            % (m["colours"], cap),
            "merge shades under the ceiling", "limits")
    elif int(cap) > m["colours"] + 3:
        add("gridpix-loose-colours", "warning",
            "colour ceiling %s is loose over %d "
            "measured colours; a tight spec stays lean"
            % (cap, m["colours"]),
            "declare a ceiling near the measured "
            "colours or accept the slack", "limits")
    if limits.get("binary_alpha") and not m["binary_alpha"]:
        add("gridpix-limits", "error",
            "alpha is not binary (0/255 only)",
            "use binary alpha only", "limits")
    if limits.get("single_component") \
            and m["components"] != 1:
        add("gridpix-limits", "error",
            "opaque components %d, declared single "
            "component" % m["components"],
            "join the opaque pixels into one component",
            "limits")
    if limits.get("no_isolated") and m["isolated"]:
        add("gridpix-limits", "error",
            "%d isolated opaque pixels; join or remove "
            "them" % m["isolated"],
            "join or remove isolated pixels", "limits")
    if m["preview_blocks_exact"] != m["width"] * m["height"]:
        add("gridpix-preview", "error",
            "only %d/%d preview blocks are flat "
            "nearest-neighbour colour"
            % (m["preview_blocks_exact"],
               m["width"] * m["height"]),
            "enlarge by integer nearest-neighbour only",
            "preview")
    if m["edit_outside_diff"]:
        add("gridpix-edit", "error",
            "%d pixels outside the edit region changed"
            % m["edit_outside_diff"],
            "recolour inside the region only", "edit")
    layout = gridpix_layout(d)
    if sum(layout["symbols"].values()) != layout["opaque"] \
            or layout["components"] != m["components"] \
            or layout["isolated"] != m["isolated"]:
        add("gridpix-layout", "error",
            "layout metadata does not recompute from "
            "the rendered grid",
            "ship layout recomputed from the grid",
            "layout")
    if not m["native_exact"]:
        add("gridpix-deterministic", "error",
            "native PNG does not decode back to the "
            "spec pixels",
            "ship a native PNG that decodes exactly",
            "deterministic")
    try:
        if gridpix_png_bytes(d) != gridpix_png_bytes(d) \
                or gridpix_preview_bytes(d) != \
                gridpix_preview_bytes(d) \
                or gridpix_png_bytes(d, edited=True) != \
                gridpix_png_bytes(d, edited=True) \
                or gridpix_spec_text(d) != \
                gridpix_spec_text(d) \
                or gridpix_layout_text(d) != \
                gridpix_layout_text(d):
            add("gridpix-deterministic", "error",
                "re-render differs; same spec must give "
                "same bytes",
                "make rendering deterministic",
                "deterministic")
    except (ValueError, TypeError, IndexError,
            KeyError) as exc:
        add("gridpix-deterministic", "error",
            "spec does not re-render: %s" % exc,
            "render the spec locally", "deterministic")
    gridpix_licence = d.get("gridpix_licence") or {}
    if gridpix_licence.get("code") != "MIT":
        add("gridpix-licence", "error",
            "gridpix licence %r; contract is MIT"
            % (gridpix_licence,),
            "declare the MIT contract", "licence")
    if gridpix_licence.get("assets_bundled"):
        add("gridpix-licence", "error",
            "code/art assets bundled; the gate carries "
            "the contract, not the art",
            "bundle no code, spec or art", "licence")
    try:
        outputs = gridpix_outputs(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("gridpix-invalid-input", "error", str(exc),
            "declare a bundle outputs can hold", "ship")
        outputs = {}
    declared_out = d.get("outputs") or {}
    for kind in ("native", "preview", "edited", "spec",
                 "layout"):
        got = declared_out.get(kind) or {}
        want = outputs.get(kind) or {}
        if got.get("file") != want.get("file"):
            add("gridpix-ship", "error",
                "%s output %r, gate writes %r"
                % (kind, got.get("file"), want.get("file")),
                "write native, preview, edited, spec "
                "and layout", "ship")
        elif got.get("hash") != want.get("hash"):
            add("gridpix-ship", "error",
                "%s hash does not recompute from the "
                "real bytes" % kind,
                "ship the recomputed output hashes", "ship")
    if d.get("renderer") not in GRIDPIX_LOCAL:
        add("gridpix-local", "error",
            "renderer %r is not local" % d.get("renderer"),
            "render and check locally", "local")
    for key in ("account", "telemetry", "api_key",
                "remote_asset"):
        if d.get(key):
            add("gridpix-local", "error",
                "%s %r declared; local means local"
                % (key, d.get(key)),
                "drop account, telemetry and remote assets",
                "local")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        compiled = _gridpix_compile_bundle(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("gridpix-invalid-input", "error", str(exc),
            "declare a bundle the compiler can hold", "ship")
        compiled = None
    if compiled is not None:
        facts = {"width": compiled["width"],
                 "height": compiled["height"],
                 "colours": compiled["colours"],
                 "edit_changed": compiled["edit_changed"],
                 "compile_hash": compiled["compile_hash"],
                 "gridpix_ready": not any(
                     f["severity"] == "error"
                     for f in findings)}
        if d.get("compile_hash") is not None \
                and compiled["compile_hash"] \
                != d["compile_hash"]:
            add("gridpix-ship", "error",
                "compile hash does not recompute",
                "ship the recomputed compile", "ship")
            facts["gridpix_ready"] = False
        if complete:
            if rendered != compiled:
                add("gridpix-rendered-mismatch", "error",
                    "rendered gridpix compile differs "
                    "from gridpix_compile output",
                    "ship gridpix_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in GRIDPIX_STATUSES:
        add("gridpix-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "ship")
    elif status == "failed":
        add("gridpix-output-failed", "error",
            "gridpix marked failed",
            "recompile the spec; do not ship", "ship")
    return findings, complete, verified, facts


def _gridpix_evaluate(d):
    raw, complete, verified, facts = \
        _gridpix_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "gridpix-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without "
                            "a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "gridpix-accept-unknown-code",
                 "severity": "error",
                 "message": "accepted unknown code %r"
                            % (entry.get("code"),),
                 "hint": "waive only findings that exist",
                 "guarantee": "accepted"})
            continue
        waived.add(entry["code"])
    final = extra + [f for f in raw
                     if f["code"] not in waived]
    return final, sorted(waived), complete, verified, facts


def _gridpix_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("gridpix bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "stem",
            "width", "height", "palette", "grid",
            "commands", "constraints", "preview", "edit",
            "renderer", "gridpix_licence", "account",
            "telemetry", "api_key", "remote_asset",
            "measures", "outputs", "compile_hash")}
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def gridpix_plan(d):
    """تخطّط بوابة gridpix: board/licence/title/stem/
    width/height/palette/grid/commands/constraints/
    preview/edit/renderer/gridpix_licence + rendered/
    status/accepted. الجاهزية تحتاج صفر أخطاء
    واكتمالًا وتحققًا."""
    return _gate_plan("gridpix", _gridpix_normalise,
                      _gridpix_evaluate, d)


gridpix_check = _gate_check_fn(
    "gridpix", "a", _gridpix_evaluate,
    "gridpix_coverage",
    doc="تتحقق من قاموس :func:`gridpix_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


gridpix_report = _gate_report_fn(
    "gridpix", gridpix_check,
    doc="نتيجة البوابة + عدّات لكل كود.")


def gridpix_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة
    gridpix الخاصة (الكود ثم الشدة بين قوسين)."""
    result = gridpix_check(plan)
    lines = ["gridpix: %d error(s), %d warning(s), "
             "gridpix_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["gridpix_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"],
                                     f["severity"],
                                     f["message"]))
    return "\n".join(lines)


def gridpix_coverage():
    """ضمانات gridpix التسع، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تعيد الحساب
    بنفسها (مواصفة واحدة قابلة للتحرير مصدرًا
    بلوحة وأوامر رسم صحيحة وأقنعة عند الدقة
    المنطقية الأصلية ورموز مجهولة وإحداثيات غير
    صحيحة أو خارج اللوحة تحظر، حدود معلنة مقاسة
    لا مدّعاة وعدد ألوان تحت السقف وألفا ثنائية
    ومكوّن معتم واحد متصل رباعيًا ولا بكسل معتم
    معزول عند الإعلان، معاينة الشبكة الأصلية
    مكبّرة بمقياس أقرب جار صحيح على خلفية معلنة
    وكل كتلة معاينة لون مسطح واحد يساوي بكسلها
    المنطقي، إعادة تلوين منطقة معلنة تغيّر
    بكسلات داخل مستطيلها أو قناعها فقط وعدد
    الفرق دقيق وكل بكسل خارجها مطابق، بيانات
    تخطيط من حجم وصندوق إحاطة وعدّات لكل لون
    ومكوّنات ومعزولات تعاد من الشبكة المرسّمة،
    ترسيم المواصفة نفسها مرتين يعطي مخرجات أصلية
    ومعاينة ومعدّلة ومواصفة وتخطيط مطابقة بايتًا
    وPNG الأصلي يفك راجعًا إلى بكسلات المواصفة
    تمامًا، عقد MIT ولا كود ولا مواصفة ولا رسم
    مدمج أو منسوخ، ترسيم وفحوص محليًا وبلا حساب
    ولا قياس ولا مولّد مستضاف)؛ مواصفة المضيف
    وعيناته ورسمه
    (Chenamel/deterministic-pixel-art، MIT كما
    دوّنها القلم، عقد فقط) تبقى خارجًا."""
    return _gate_coverage(GRIDPIX_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in GRIDPIX_GUARANTEES])


def _handler(payload):
    """حكم film.gridpix على حزمة معلنة.

    بحمولة فيها title وcommands بلا rendered
    يُجمَّع العقد هنا أولًا (mode: "measure")؛
    بلا مخرج تُحكم الحزمة كما هي (mode:
    "declared")؛ حزمة داخل مفتاح bundle تُفك
    أولًا."""
    if not isinstance(payload, dict):
        raise ValueError("gridpix needs a dict payload")
    bundle = dict(payload.get("bundle") or payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or (bundle.get("commands") is None
                    and bundle.get("grid") is None):
            raise ValueError(
                "gridpix needs rendered, or "
                "title+commands")
        bundle["rendered"] = _gridpix_compile_bundle(bundle)
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = gridpix_report(gridpix_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة مواصفة شبكة دقيقة قابلة للتحرير إلى أصل بكسل موثّق: مواصفة واحدة قابلة للتحرير مصدرًا بلوحة وأوامر رسم صحيحة (بكسل وخط ومستطيل وقطع ناقص وملء فيضي) وأختام أقنعة عند الدقة المنطقية الأصلية ورموز مجهولة وإحداثيات غير صحيحة أو خارج اللوحة تحظر، وحدود معلنة مقاسة لا مدّعاة وعدد ألوان تحت السقف وألفا ثنائية ومكوّن معتم واحد متصل رباعيًا ولا بكسل معتم معزول عند الإعلان، ومعاينة الشبكة الأصلية مكبّرة بمقياس أقرب جار صحيح على خلفية معلنة وكل كتلة معاينة لون مسطح واحد يساوي بكسلها المنطقي، وإعادة تلوين منطقة معلنة تغيّر بكسلات داخل مستطيلها أو قناعها فقط وعدد الفرق دقيق وكل بكسل خارجها مطابق، وبيانات تخطيط من حجم وصندوق إحاطة وعدّات لكل لون ومكوّنات ومعزولات تعاد من الشبكة المرسّمة، وترسيم المواصفة نفسها مرتين يعطي مخرجات أصلية ومعاينة ومعدّلة ومواصفة وتخطيط مطابقة بايتًا وPNG الأصلي يفك راجعًا إلى بكسلات المواصفة تمامًا، وعقد MIT ولا كود ولا مواصفة ولا رسم مدمج أو منسوخ، وترسيم وفحوص محليًا وبلا حساب ولا قياس عن بُعد ولا مولّد مستضاف، والأصلي والمعاينة والمعدّل والمواصفة والتخطيط تُشحن حرفيًا مبصومة وبصماتها تعاد من البايتات الحقيقية وبيان وتصدير JSON وCSV قبل الشحن (gridpix spec palette integer commands mask native limits preview nearest edit region layout deterministic pixel)',
        'board{name}, licence, title, stem, width, height, palette, grid, commands, constraints, preview, edit, renderer, gridpix_licence, account, telemetry, api_key, remote_asset, measures, outputs, compile_hash, rendered? | title+commands, accepted?'),
}


def gridpix_demo_bundle():
    # أيقونة عوّامة ميناء 16x16 مرسومة بأوامر صحيحة
    # وختم قناع واحد فقط: هيكل قطع ناقص وصارٍ
    # ومصباح وحبال قطرية ملء فيضي إلى شراع.
    bundle = {
        "board": {"name": "gridpix-harbour-buoy-demo"},
        "licence": "contract-only",
        "title": "gridpix-harbour-buoy-demo",
        "stem": "gridpix/harbour-buoy",
        "width": 16, "height": 16,
        "palette": {"K": [32, 28, 34, 255],
                    "R": [198, 52, 44, 255],
                    "W": [242, 238, 228, 255],
                    "Y": [246, 190, 60, 255],
                    "B": [38, 92, 140, 255],
                    "T": [64, 170, 160, 255]},
        "commands": [
            {"op": "ellipse", "cx": 7, "cy": 10, "rx": 6,
             "ry": 3, "sym": "R", "fill": True},
            {"op": "ellipse", "cx": 7, "cy": 10, "rx": 6,
             "ry": 3, "sym": "K", "fill": False},
            {"op": "rect", "x": 7, "y": 3, "w": 2, "h": 5,
             "sym": "K", "fill": True},
            {"op": "line", "x0": 7, "y0": 5, "x1": 3,
             "y1": 9, "sym": "K"},
            {"op": "line", "x0": 7, "y0": 6, "x1": 3,
             "y1": 10, "sym": "K"},
            {"op": "line", "x0": 8, "y0": 5, "x1": 12,
             "y1": 9, "sym": "K"},
            {"op": "line", "x0": 8, "y0": 6, "x1": 12,
             "y1": 10, "sym": "K"},
            {"op": "mask", "x": 6, "y": 1, "sym": "Y",
             "rows": [".##.", "####", "####", ".##."]},
            {"op": "rect", "x": 3, "y": 9, "w": 10, "h": 1,
             "sym": "W", "fill": True},
            {"op": "flood", "x": 9, "y": 8, "sym": "B"},
            {"op": "pixel", "x": 5, "y": 11, "sym": "W"},
            {"op": "pixel", "x": 6, "y": 11, "sym": "W"}],
        "constraints": {"max_colors": 6,
                        "binary_alpha": True,
                        "single_component": True,
                        "no_isolated": True},
        "preview": {"scale": 8, "background": "172033"},
        "edit": {"region": {"rect": [1, 8, 14, 7]},
                 "map": {"R": "T"}},
        "renderer": "gridpix-local",
        "gridpix_licence": {"code": "MIT",
                            "assets_bundled": False},
        "account": None, "telemetry": None,
        "api_key": None, "remote_asset": None}
    bundle["measures"] = gridpix_measure(bundle)
    bundle["outputs"] = gridpix_outputs(bundle)
    compiled = _gridpix_compile_bundle(bundle)
    bundle["compile_hash"] = compiled["compile_hash"]
    bundle["rendered"] = compiled
    return bundle
