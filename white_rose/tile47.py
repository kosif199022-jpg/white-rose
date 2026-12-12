"""
بوابة أطلس بلاطات تلقائية من 47 بلاطة
(film.tile47).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``tile47`` في القلم الحي: أفكار سير عمل
مدروسة 2026-12-13 من JaySpiffy/GameAssetStudio
(MIT كما دوّنها القلم من README — استوديو أصول
ثنائية الأبعاد محلي يعلن بلاطات تلقائية من 47
بلاطة إلى جانب أعمال السبرايت وخرائط النورمال؛
الاستوديو ومولّداته ومضيفاته تبقى خارجًا، عقد
فقط). لا كود ولا مواصفة ولا رسم منسوخ عدا بيانات
الإثبات الاصطناعية نفسها التي هي العقد. البوابة
تختزل فعلًا قناع الجيران الثمانية لكل خلية ممتلئة
(القطر لا يُحتسب إلا بحضور الحافتين المجاورتين،
فيُطوى 256 قناعًا إلى 47 بلاطة قانونية بالضبط)،
وترسّم كل بلاطة قانونية إجرائيًا بزوايا خارجية
مستديرة وشقوق قطرية، وتصيّر الخريطة كلها من تلك
البلاطات، وتقيس استمرارية الدرز بين الخلايا
الممتلئة المتجاورة بكسلًا ببكسل. حقل رخصة الكود
في حزمة القلم (``licence`` قاموس) يُحمل هنا باسم
``tile47_licence`` لأن ``licence`` في نمط الوردة
هو عقد النقل نفسه؛ تصدير JSON بصيغة حزمة القلم
يعيد التسمية، ولا تتغير أي بصمة إثبات.

الفرق عن القدرات القريبة (تحقّق من
capabilities.json: لا مكافئ مسجّل):
``render.texture_atlas`` أطلس نسيج عام،
و``render.tiled_upscale`` تكبير مبلَّط،
و``film.cosprite`` و``film.sprite_manifest``
دفاتر وبيانات سبرايت؛ tile47 تختزل أقنعة الجيران
الثمانية إلى 47 بلاطة قانونية وترسّم الأطلس
والخريطة وتقيس الدرزات بين الخلايا الممتلئة.

- :func:`tile47_reduce` اختزال قناع جيران.
- :func:`tile47_canonical_masks` البلاطات الـ47.
- :func:`tile47_masks` أقنعة كل خلية ممتلئة.
- :func:`tile47_tile_pixels` بكسلات بلاطة واحدة.
- :func:`tile47_map_pixels` بكسلات الخريطة.
- :func:`tile47_atlas_pixels` بكسلات الأطلس.
- :func:`tile47_map_bytes` خريطة PNG الحقيقية.
- :func:`tile47_atlas_bytes` أطلس PNG الحقيقي.
- :func:`tile47_spec_text` مواصفة JSON القانونية.
- :func:`tile47_masks_text` جدول الأقنعة CSV.
- :func:`tile47_measure` قياسات الاختزال والدرز.
- :func:`tile47_outputs` المخرجات وبصماتها.
- :func:`tile47_compile` تجميع العقد وحكمه.
- :func:`tile47_manifest_text` بيان العقد.
- :func:`tile47_export_json_text` تصدير JSON.
- :func:`tile47_export_csv_text` تصدير CSV.
- :func:`tile47_demo_bundle` حزمة العرض الواقعية.
البوابة ``tile47_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, stem,
grid, tile, colours, constraints, renderer,
tile47_licence, account, telemetry, api_key,
remote_asset, measures, outputs, compile_hash,
rendered, status, accepted} بتسع ضمانات.
الإعفاءات بكود دقيق + سبب. الفحص مربوط بمصنع
``gate_check_fn`` المشترك، ومساعد البصمة مربوط
بالمشترك. تحذير واحد خاص بالوردة: سقف خلايا
معزولة معلن أكبر من عدد المعزولة المقاس فعلًا
يترك خلايا وحيدة مسموحة بلا حاجة فتحذّر (القلم
لا تحذير عنده؛ موثّق، ولا يغيّر حقائق الإثبات
الجيدة/السيئة).

حد صريح: مضيف JaySpiffy/GameAssetStudio (MIT كما
دوّنها القلم، عقد فقط) ومولّداته وعيناته ورسمه
تبقى خارجًا؛ البوابة تختزل وترسّم وتحكم هنا
محليًا فقط، ولا يُدّعى أن المضيف شُغّل.
"""
import csv
import io
import json

from .gate_report import gate_plan as _gate_plan
from .gate_report import \
    gate_check_fn as _gate_check_fn
from .gate_report import gate_report_fn as _gate_report_fn
from .gate_report import \
    gate_coverage as _gate_coverage
from .gate_report import gate_hash as _gate_hash

CAPABILITY = "film.tile47"

TILE47_GUARANTEES = (
    ("mask", "every filled cell's tile comes from its real "
     "8-neighbour mask; a corner bit survives reduction only "
     "when both adjacent edge neighbours are filled"),
    ("canonical", "reducing all 256 masks yields exactly 47 "
     "canonical tiles and the atlas carries every one of "
     "them, in canonical order, none missing or duplicated"),
    ("seam", "adjacent filled cells meet without a seam: the "
     "shared-edge pixel columns/rows are both fully opaque, "
     "measured pair by pair, zero mismatches"),
    ("shape", "tiles are rasterised, not asserted: missing "
     "edges inset with rounded corners, a missing diagonal "
     "between two present edges cuts a corner notch, border "
     "pixels take the edge colour"),
    ("limits", "declared limits are measured: isolated cells "
     "under their ceiling and distinct masks used at or "
     "above their floor"),
    ("deterministic", "rendering the same map twice gives "
     "byte-identical map, atlas, spec and mask outputs"),
    ("licence", "contract MIT; no code or art bundled or "
     "copied"),
    ("local", "masking, rasterising and checks run locally; "
     "no account, telemetry or hosted generator"),
    ("ship", "map, atlas, spec and masks shipped verbatim "
     "and hashed; hashes recompute from the real bytes"))
TILE47_STATUSES = ("completed", "failed")
TILE47_LOCAL = ("local", "mock", "living-pen",
                "tile47-local", "browser-local")

_tile47_hash = _gate_hash

# بتات الجيران باتجاه عقارب الساعة من الشمال.
_N, _NE, _E, _SE, _S, _SW, _W, _NW = (
    1, 2, 4, 8, 16, 32, 64, 128)
_DIRS = ((0, -1, _N), (1, -1, _NE), (1, 0, _E), (1, 1, _SE),
         (0, 1, _S), (-1, 1, _SW), (-1, 0, _W), (-1, -1, _NW))
_CORNERS = ((_NE, _N, _E), (_SE, _S, _E),
            (_SW, _S, _W), (_NW, _N, _W))


def tile47_reduce(mask):
    """إسقاط بتات الأقطار التي لا تحضر حافتاها معًا."""
    mask = int(mask) & 255
    for corner, edge_a, edge_b in _CORNERS:
        if not (mask & edge_a and mask & edge_b):
            mask &= ~corner
    return mask


def tile47_canonical_masks():
    """الأقنعة القانونية الـ47 مرتبة، من اختزال 256."""
    return sorted({tile47_reduce(m) for m in range(256)})


def _colour(value, what):
    if (not isinstance(value, (list, tuple)) or len(value) != 4
            or any(isinstance(c, bool) or not isinstance(c, int)
                   or c < 0 or c > 255 for c in value)):
        raise ValueError("%s %r; RGBA ints 0-255 only"
                         % (what, value))
    return tuple(value)


def _spec(bundle):
    grid = bundle.get("grid") or []
    if not grid or any(not isinstance(r, str) or not r
                       for r in grid):
        raise ValueError("grid must be non-empty strings")
    cols = len(grid[0])
    if any(len(r) != cols for r in grid):
        raise ValueError("grid rows must all be %d cells" % cols)
    for row in grid:
        for sym in row:
            if sym not in "#.":
                raise ValueError(
                    "grid symbol %r; '#' filled, '.' empty" % sym)
    tile = bundle.get("tile")
    if (isinstance(tile, bool) or not isinstance(tile, int)
            or tile < 4 or tile > 64):
        raise ValueError("tile %r; int 4-64 only" % (tile,))
    colours = {k: _colour((bundle.get("colours") or {}).get(k), k)
               for k in ("fill", "edge", "bg")}
    if not any("#" in r for r in grid):
        raise ValueError("at least one filled cell required")
    return grid, cols, len(grid), tile, colours


def tile47_masks(bundle):
    """{(x, y): (قناع خام، مختزل، مؤشر بلاطة)} للممتلئة."""
    grid, cols, rows, _tile, _c = _spec(bundle)
    index = {m: i for i, m in
             enumerate(tile47_canonical_masks())}
    out = {}
    for y in range(rows):
        for x in range(cols):
            if grid[y][x] != "#":
                continue
            raw = 0
            for dx, dy, bit in _DIRS:
                nx, ny = x + dx, y + dy
                if (0 <= nx < cols and 0 <= ny < rows
                        and grid[ny][nx] == "#"):
                    raw |= bit
            reduced = tile47_reduce(raw)
            out[(x, y)] = (raw, reduced, index[reduced])
    return out


def _inside(mask, tile, x, y):
    """هل البكسل داخل شكل البلاطة المختزلة؟"""
    margin = max(1, tile // 4)
    # حافة غائبة: إزاحة للداخل، مع استدارة الركن حيث
    # تغيب الحافة العمودية أيضًا.
    for bit, dist, along, other_a, other_b in (
            (_N, y, x, _W, _E), (_S, tile - 1 - y, x, _W, _E),
            (_W, x, y, _N, _S), (_E, tile - 1 - x, y, _N, _S)):
        if mask & bit or dist >= margin:
            continue
        ends = []
        if not mask & other_a:
            ends.append(along)
        if not mask & other_b:
            ends.append(tile - 1 - along)
        if not ends:
            return False
        d = min(ends)
        if d >= margin:
            return False
        cx = margin - 1 - d
        cy = margin - 1 - dist
        if cx * cx + cy * cy > (margin - 1) ** 2:
            return False
    # قطر غائب بين حافتين حاضرتين: شق ركني بربع قرص.
    for corner, edge_a, edge_b, cx0, cy0 in (
            (_NE, _N, _E, tile - 1, 0),
            (_SE, _S, _E, tile - 1, tile - 1),
            (_SW, _S, _W, 0, tile - 1),
            (_NW, _N, _W, 0, 0)):
        if (mask & edge_a and mask & edge_b
                and not mask & corner):
            dx = abs(x - cx0)
            dy = abs(y - cy0)
            if (dx < margin and dy < margin
                    and (margin - 1 - dx) ** 2
                    + (margin - 1 - dy) ** 2
                    > (margin - 1) ** 2):
                return False
    return True


def _shape(mask, tile):
    return [[_inside(mask, tile, x, y) for x in range(tile)]
            for y in range(tile)]


def tile47_tile_pixels(bundle, mask):
    """بكسلات بلاطة واحدة: حدود بلون الحافة،
    وداخل بلون الملء، وخارج الشكل شفاف."""
    _g, _c, _r, tile, colours = _spec(bundle)
    mask = tile47_reduce(mask)
    shape = _shape(mask, tile)
    # الجار خارج البلاطة يُحتسب داخلًا فقط إن كانت
    # خلية ذلك الجانب ممتلئة، فلا حدود على الدرزات.
    side = {(0, -1): _N, (0, 1): _S, (-1, 0): _W, (1, 0): _E}
    pixels = []
    for y in range(tile):
        row = []
        for x in range(tile):
            if not shape[y][x]:
                row.append((0, 0, 0, 0))
                continue
            border = False
            for (dx, dy), bit in side.items():
                nx, ny = x + dx, y + dy
                if 0 <= nx < tile and 0 <= ny < tile:
                    if not shape[ny][nx]:
                        border = True
                elif not mask & bit:
                    border = True
            row.append(colours["edge"] if border
                       else colours["fill"])
        pixels.append(row)
    return pixels


def _png(pixels):
    from PIL import Image
    height = len(pixels)
    width = len(pixels[0]) if height else 0
    img = Image.new("RGBA", (width, height))
    img.putdata([px for row in pixels for px in row])
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _blit(canvas, cell, ox, oy):
    for py, row in enumerate(cell):
        for px, value in enumerate(row):
            if value[3]:
                canvas[oy + py][ox + px] = value


def tile47_map_pixels(bundle):
    """الخريطة كلها مركبة من بلاطات خلاياها فوق الخلفية."""
    _grid, cols, rows, tile, colours = _spec(bundle)
    masks = tile47_masks(bundle)
    cache = {}
    pixels = [[colours["bg"]] * (cols * tile)
              for _ in range(rows * tile)]
    for (x, y), (_raw, reduced, _i) in masks.items():
        if reduced not in cache:
            cache[reduced] = tile47_tile_pixels(bundle, reduced)
        _blit(pixels, cache[reduced], x * tile, y * tile)
    return pixels


def tile47_atlas_pixels(bundle):
    """الأطلس: البلاطات الـ47 كلها بترتيبها القانوني،
    ثمانٍ في الصف، فوق الخلفية."""
    _g, _c, _r, tile, colours = _spec(bundle)
    masks = tile47_canonical_masks()
    atlas_cols = 8
    atlas_rows = (len(masks) + atlas_cols - 1) // atlas_cols
    pixels = [[colours["bg"]] * (atlas_cols * tile)
              for _ in range(atlas_rows * tile)]
    for i, mask in enumerate(masks):
        _blit(pixels, tile47_tile_pixels(bundle, mask),
              (i % atlas_cols) * tile, (i // atlas_cols) * tile)
    return pixels


def tile47_map_bytes(bundle):
    """خريطة PNG الحقيقية."""
    return _png(tile47_map_pixels(bundle))


def tile47_atlas_bytes(bundle):
    """أطلس PNG الحقيقي."""
    return _png(tile47_atlas_pixels(bundle))


def tile47_spec_text(bundle):
    """مواصفة JSON القانونية: خريطة وبلاطة وألوان وحدود."""
    body = {key: bundle.get(key) for key in (
        "title", "grid", "tile", "colours", "constraints")}
    return json.dumps(body, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def tile47_masks_text(bundle):
    """جدول أقنعة كل خلية ممتلئة CSV بترتيب الصفوف."""
    masks = tile47_masks(bundle)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["x", "y", "mask_raw", "mask_reduced",
                     "tile_index"])
    for (x, y) in sorted(masks, key=lambda p: (p[1], p[0])):
        raw, reduced, idx = masks[(x, y)]
        writer.writerow([x, y, raw, reduced, idx])
    return buf.getvalue()


def tile47_measure(bundle):
    """قياسات معادة من الخريطة والأطلس المرسومين فعلًا:
    خلايا وأقنعة مميزة ومعزولة وأزواج درز وعدم تطابقها
    وبكسلات ملء وحافة وأبعاد الخريطة والأطلس."""
    _grid, cols, rows, tile, colours = _spec(bundle)
    masks = tile47_masks(bundle)
    canonical = tile47_canonical_masks()
    # فحص الدرز على الخريطة المصيّرة نفسها: لكل زوج
    # ممتلئ متجاور أفقيًا أو عموديًا يجب أن يكون خطا
    # الحافة المشتركة معتمين بالكامل.
    pixels = tile47_map_pixels(bundle)
    seam_pairs = seam_mismatches = 0
    for (x, y) in masks:
        if (x + 1, y) in masks:
            seam_pairs += 1
            for py in range(tile):
                left = pixels[y * tile + py][(x + 1) * tile - 1]
                right = pixels[y * tile + py][(x + 1) * tile]
                if not left[3] or not right[3]:
                    seam_mismatches += 1
        if (x, y + 1) in masks:
            seam_pairs += 1
            for px in range(tile):
                top = pixels[(y + 1) * tile - 1][x * tile + px]
                bottom = pixels[(y + 1) * tile][x * tile + px]
                if not top[3] or not bottom[3]:
                    seam_mismatches += 1
    flat = [px for row in pixels for px in row]
    atlas = tile47_atlas_pixels(bundle)
    return {
        "cols": cols, "rows": rows, "tile": tile,
        "filled": len(masks),
        "empty": cols * rows - len(masks),
        "distinct_masks": len({v[1] for v in masks.values()}),
        "canonical_tiles": len(canonical),
        "atlas_tiles": len(canonical),
        "isolated": sum(1 for v in masks.values() if v[1] == 0),
        "seam_pairs": seam_pairs,
        "seam_mismatches": seam_mismatches,
        "fill_pixels": sum(1 for px in flat
                           if px == colours["fill"]),
        "edge_pixels": sum(1 for px in flat
                           if px == colours["edge"]),
        "map_w": len(pixels[0]), "map_h": len(pixels),
        "atlas_w": len(atlas[0]), "atlas_h": len(atlas)}


def tile47_outputs(bundle):
    """خريطة وأطلس ومواصفة وأقنعة، بصمات معادة من
    البايتات والنصوص الحقيقية."""
    stem = bundle.get("stem") or "project"
    return {
        "map": {"file": stem + "_map.png", "hash": _tile47_hash(
            tile47_map_bytes(bundle).hex())},
        "atlas": {"file": stem + "_atlas.png",
                  "hash": _tile47_hash(
                      tile47_atlas_bytes(bundle).hex())},
        "spec": {"file": stem + "_spec.json",
                 "hash": _tile47_hash(tile47_spec_text(bundle))},
        "masks": {"file": stem + "_masks.csv",
                  "hash": _tile47_hash(
                      tile47_masks_text(bundle))}}


def tile47_compile(title, bundle):
    """تجميع العقد: ممتلئة ومميزة وقانونية ودرزات."""
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    m = tile47_measure(bundle)
    body = {"title": title, "filled": m["filled"],
            "distinct_masks": m["distinct_masks"],
            "canonical_tiles": m["canonical_tiles"],
            "seam_mismatches": m["seam_mismatches"],
            "outputs": {k: v["file"] for k, v in
                        tile47_outputs(bundle).items()}}
    body["compile_hash"] = _tile47_hash(body)
    return body


def _tile47_compile_bundle(b):
    return tile47_compile(b.get("title"), b)


def tile47_manifest_text(bundle):
    """بيان العقد: ممتلئة ومميزة وقانونية ومخرجات."""
    compiled = _tile47_compile_bundle(bundle)
    outputs = tile47_outputs(bundle)
    lines = ["tile47 %s" % compiled["title"],
             "filled %d distinct %d canonical %d "
             "seam_mismatches %d"
             % (compiled["filled"], compiled["distinct_masks"],
                compiled["canonical_tiles"],
                compiled["seam_mismatches"])]
    for name in sorted(outputs):
        lines.append("%s %s %s" % (name, outputs[name]["file"],
                                   outputs[name]["hash"]))
    lines.append("compile %s" % compiled["compile_hash"])
    return "\n".join(lines) + "\n"


def tile47_export_json_text(bundle):
    """تصدير JSON للحزمة كما أُعطيت."""
    return json.dumps(bundle, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def tile47_export_csv_text(bundle):
    """تصدير CSV للقياسات المعادة."""
    m = tile47_measure(bundle)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["measure", "value"])
    for key in sorted(m):
        writer.writerow([key, m[key]])
    return buf.getvalue()


def _tile47_raw_findings(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message,
                         "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("tile47-invalid-input", "error",
            "tile47 bundle must be a dict",
            "declare a tile47 bundle", "local")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("tile47-board-undeclared", "error",
            "tile47 name not declared",
            "declare board {name}", "local")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("tile47-licence", "error",
            "licence %r is not contract-only "
            "(JaySpiffy/GameAssetStudio, MIT as Pen "
            "documented 2026-12-13; 47-tile autotiles "
            "from a terrain map; house pattern "
            "contract-only, host generators/art outside, "
            "no code or art copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied",
            "licence")
    try:
        m = tile47_measure(d)
    except (ValueError, TypeError, IndexError,
            KeyError) as exc:
        add("tile47-mask", "error",
            "map does not autotile: %s" % exc,
            "declare a map the masks can reduce", "mask")
        return findings, isinstance(d.get("rendered"), dict), \
            False, {}
    declared = d.get("measures") or {}
    for key in sorted(m):
        if declared.get(key) != m[key]:
            add("tile47-mask", "error",
                "measures declare %s=%r, map measures %r"
                % (key, declared.get(key), m[key]),
                "ship the recomputed measures", "mask")
    if m["canonical_tiles"] != 47 or m["atlas_tiles"] != 47 \
            or declared.get("canonical_tiles") not in (None, 47) \
            or declared.get("atlas_tiles") not in (None, 47):
        add("tile47-canonical", "error",
            "canonical tiles %d, atlas %d; the 47-tile "
            "set must be complete"
            % (m["canonical_tiles"], m["atlas_tiles"]),
            "carry every canonical tile in order",
            "canonical")
    if m["seam_mismatches"]:
        add("tile47-seam", "error",
            "%d seam pixel mismatches between filled "
            "neighbours; tiles must meet opaque-to-opaque"
            % m["seam_mismatches"],
            "meet filled neighbours opaque-to-opaque",
            "seam")
    colours = d.get("colours") or {}
    tile = m["tile"]
    full = tile47_tile_pixels(d, 255)
    lone = tile47_tile_pixels(d, 0)
    notch = tile47_tile_pixels(d, _N | _E)
    if list(colours.get("fill") or []) \
            == list(colours.get("edge") or []) \
            or not all(px[3] for row in full for px in row) \
            or lone[0][0][3] or not lone[tile // 2][tile // 2][3] \
            or notch[0][tile - 1][3] \
            or not notch[tile // 2][tile - 1][3]:
        add("tile47-shape", "error",
            "tiles do not rasterise their shape: fill and "
            "edge colours must differ, the full tile is "
            "solid, the isolated tile rounds its corners "
            "and a missing diagonal notches its corner",
            "rasterise rounded insets and diagonal "
            "notches with a distinct edge colour", "shape")
    limits = d.get("constraints") or {}
    cap = limits.get("max_isolated")
    if cap is None or m["isolated"] > int(cap):
        add("tile47-limits", "error",
            "isolated cells %d, ceiling %r; join or "
            "remove lone cells" % (m["isolated"], cap),
            "join or remove lone cells", "limits")
    elif int(cap) > m["isolated"]:
        add("tile47-loose-isolated", "warning",
            "isolated ceiling %s allows lone cells the "
            "map does not have (%d measured); a tight "
            "ceiling keeps the terrain joined"
            % (cap, m["isolated"]),
            "declare the measured isolated count as "
            "the ceiling or accept the slack", "limits")
    floor = limits.get("min_distinct_masks")
    if floor is None or m["distinct_masks"] < int(floor):
        add("tile47-limits", "error",
            "distinct masks used %d, floor %r; the map "
            "does not exercise the tileset"
            % (m["distinct_masks"], floor),
            "exercise more of the tileset", "limits")
    try:
        if tile47_map_bytes(d) != tile47_map_bytes(d) \
                or tile47_atlas_bytes(d) \
                != tile47_atlas_bytes(d) \
                or tile47_spec_text(d) != tile47_spec_text(d) \
                or tile47_masks_text(d) != tile47_masks_text(d):
            add("tile47-deterministic", "error",
                "re-render differs; same map must give "
                "same bytes",
                "make masking and rasterising "
                "deterministic", "deterministic")
    except (ValueError, TypeError, IndexError,
            KeyError) as exc:
        add("tile47-deterministic", "error",
            "map does not re-render: %s" % exc,
            "render the map and atlas locally",
            "deterministic")
    tile47_licence = d.get("tile47_licence") or {}
    if tile47_licence.get("code") != "MIT":
        add("tile47-licence", "error",
            "tile47 licence %r; contract is MIT"
            % (tile47_licence,),
            "declare the MIT contract", "licence")
    if tile47_licence.get("assets_bundled"):
        add("tile47-licence", "error",
            "code/art assets bundled; the gate carries "
            "the contract, not the art",
            "bundle no code or art", "licence")
    try:
        outputs = tile47_outputs(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("tile47-invalid-input", "error", str(exc),
            "declare a bundle outputs can hold", "ship")
        outputs = {}
    declared_out = d.get("outputs") or {}
    for kind in ("map", "atlas", "spec", "masks"):
        got = declared_out.get(kind) or {}
        want = outputs.get(kind) or {}
        if got.get("file") != want.get("file"):
            add("tile47-ship", "error",
                "%s output %r, gate writes %r"
                % (kind, got.get("file"), want.get("file")),
                "write map, atlas, spec and masks", "ship")
        elif got.get("hash") != want.get("hash"):
            add("tile47-ship", "error",
                "%s hash does not recompute from the "
                "real bytes" % kind,
                "ship the recomputed output hashes", "ship")
    if d.get("renderer") not in TILE47_LOCAL:
        add("tile47-local", "error",
            "renderer %r is not local" % d.get("renderer"),
            "mask and rasterise locally", "local")
    for key in ("account", "telemetry", "api_key",
                "remote_asset"):
        if d.get(key):
            add("tile47-local", "error",
                "%s %r declared; local means local"
                % (key, d.get(key)),
                "drop account, telemetry and remote assets",
                "local")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        compiled = _tile47_compile_bundle(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("tile47-invalid-input", "error", str(exc),
            "declare a bundle the compiler can hold", "ship")
        compiled = None
    if compiled is not None:
        facts = {"filled": compiled["filled"],
                 "distinct_masks": compiled["distinct_masks"],
                 "canonical_tiles": compiled["canonical_tiles"],
                 "seam_mismatches": compiled["seam_mismatches"],
                 "compile_hash": compiled["compile_hash"],
                 "tile47_ready": not any(
                     f["severity"] == "error"
                     for f in findings)}
        if d.get("compile_hash") is not None \
                and compiled["compile_hash"] \
                != d["compile_hash"]:
            add("tile47-ship", "error",
                "compile hash does not recompute",
                "ship the recomputed compile", "ship")
            facts["tile47_ready"] = False
        if complete:
            if rendered != compiled:
                add("tile47-rendered-mismatch", "error",
                    "rendered tile47 compile differs from "
                    "tile47_compile output",
                    "ship tile47_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in TILE47_STATUSES:
        add("tile47-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "ship")
    elif status == "failed":
        add("tile47-output-failed", "error",
            "tile47 marked failed",
            "recompile the atlas; do not ship", "ship")
    return findings, complete, verified, facts


def _tile47_evaluate(d):
    raw, complete, verified, facts = \
        _tile47_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "tile47-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without "
                            "a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "tile47-accept-unknown-code",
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


def _tile47_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("tile47 bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "stem", "grid",
            "tile", "colours", "constraints", "renderer",
            "tile47_licence", "account", "telemetry",
            "api_key", "remote_asset", "measures",
            "outputs", "compile_hash")}
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def tile47_plan(d):
    """تخطّط بوابة tile47: board/licence/title/stem/
    grid/tile/colours/constraints/renderer/
    tile47_licence + rendered/status/accepted.
    الجاهزية تحتاج صفر أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("tile47", _tile47_normalise,
                      _tile47_evaluate, d)


tile47_check = _gate_check_fn(
    "tile47", "a", _tile47_evaluate,
    "tile47_coverage",
    doc="تتحقق من قاموس :func:`tile47_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


tile47_report = _gate_report_fn(
    "tile47", tile47_check,
    doc="نتيجة البوابة + عدّات لكل كود.")


def tile47_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة
    tile47 الخاصة (الكود ثم الشدة بين قوسين)."""
    result = tile47_check(plan)
    lines = ["tile47: %d error(s), %d warning(s), "
             "tile47_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["tile47_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"],
                                     f["severity"],
                                     f["message"]))
    return "\n".join(lines)


def tile47_coverage():
    """ضمانات tile47 التسع، كلها مفروضة، مع تغطية
    خط صادقة: الوردة البيضاء تعيد الحساب بنفسها
    (بلاطة كل خلية ممتلئة من قناع جيرانها الثمانية
    الحقيقي وبت القطر لا ينجو من الاختزال إلا
    بحضور الحافتين المجاورتين ممتلئتين، اختزال
    الأقنعة الـ256 يعطي 47 بلاطة قانونية بالضبط
    والأطلس يحملها كلها بترتيبها القانوني بلا نقص
    ولا تكرار، الخلايا الممتلئة المتجاورة تلتقي
    بلا درز وعمودا أو صفا الحافة المشتركة معتمان
    بالكامل مقاسين زوجًا زوجًا بصفر عدم تطابق،
    البلاطات مرسّمة لا مدّعاة والحواف الغائبة
    مزاحة بزوايا مستديرة وقطر غائب بين حافتين
    حاضرتين يشق الركن وبكسلات الحدود بلون الحافة،
    الحدود المعلنة مقاسة والمعزولة تحت سقفها
    والأقنعة المميزة المستخدمة عند أرضيتها أو
    فوقها، تصيير الخريطة نفسها مرتين يعطي خريطة
    وأطلسًا ومواصفة وأقنعة مطابقة بايتًا، عقد MIT
    ولا كود ولا رسم مدمج أو منسوخ، إخفاء الأقنعة
    والترسيم والفحوص محليًا وبلا حساب ولا قياس
    ولا مولّد مستضاف، الخريطة والأطلس والمواصفة
    والأقنعة تُشحن حرفيًا مبصومة والبصمات تعاد من
    البايتات الحقيقية)؛ مولّدات المضيف ورسمه
    (JaySpiffy/GameAssetStudio، MIT كما دوّنها
    القلم، عقد فقط) تبقى خارجًا."""
    return _gate_coverage(TILE47_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in TILE47_GUARANTEES])


def _handler(payload):
    """حكم film.tile47 على حزمة معلنة.

    بحمولة فيها title وgrid بلا rendered يُجمَّع
    العقد هنا أولًا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")؛ حزمة
    داخل مفتاح bundle تُفك أولًا."""
    if not isinstance(payload, dict):
        raise ValueError("tile47 needs a dict payload")
    bundle = dict(payload.get("bundle") or payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("grid") is None:
            raise ValueError(
                "tile47 needs rendered, or title+grid")
        bundle["rendered"] = _tile47_compile_bundle(bundle)
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = tile47_report(tile47_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة أطلس بلاطات تلقائية من 47 بلاطة من خريطة تضاريس: بلاطة كل خلية ممتلئة من قناع جيرانها الثمانية الحقيقي وبت القطر لا ينجو من الاختزال إلا بحضور الحافتين المجاورتين ممتلئتين، واختزال الأقنعة الـ256 يعطي 47 بلاطة قانونية بالضبط والأطلس يحملها كلها بترتيبها القانوني بلا نقص ولا تكرار، والخلايا الممتلئة المتجاورة تلتقي بلا درز وخطا الحافة المشتركة معتمان بالكامل مقاسين زوجًا زوجًا بصفر عدم تطابق، والبلاطات مرسّمة لا مدّعاة والحواف الغائبة مزاحة بزوايا مستديرة وقطر غائب بين حافتين حاضرتين يشق الركن وبكسلات الحدود بلون الحافة، والحدود المعلنة مقاسة والمعزولة تحت سقفها والأقنعة المميزة المستخدمة عند أرضيتها أو فوقها، وتصيير الخريطة نفسها مرتين يعطي خريطة وأطلسًا ومواصفة وأقنعة مطابقة بايتًا، وعقد MIT ولا كود ولا رسم مدمج أو منسوخ، وإخفاء الأقنعة والترسيم والفحوص محليًا وبلا حساب ولا قياس عن بُعد ولا مولّد مستضاف، والخريطة والأطلس والمواصفة والأقنعة تُشحن حرفيًا مبصومة والبصمات تعاد من البايتات الحقيقية وبيان وتصدير JSON وCSV قبل الشحن (tile47 autotile 47-tile mask canonical atlas seam terrain map isolated notch)',
        'board{name}, licence, title, stem, grid, tile, colours, constraints, renderer, tile47_licence, account, telemetry, api_key, remote_asset, measures, outputs, compile_hash, rendered? | title+grid, accepted?'),
}


def tile47_demo_bundle():
    # جزيرة ميناء: ساحل كتلة وبحيرة ثقب وشبه جزيرة
    # وقرص قطري وخلية عوامة وحيدة (معزولة=1).
    grid = [
        "..............",
        "...#####......",
        "..#######..#..",
        ".####..####...",
        ".###....###...",
        ".####..####...",
        "..########....",
        "...######.....",
        "....##........",
        "....#.........",
    ]
    bundle = {
        "board": {"name": "tile47-harbour-island-demo"},
        "licence": "contract-only",
        "title": "tile47-harbour-island-demo",
        "stem": "tile47/harbour-island",
        "grid": grid, "tile": 16,
        "colours": {"fill": [92, 168, 92, 255],
                    "edge": [46, 96, 54, 255],
                    "bg": [36, 84, 128, 255]},
        "constraints": {"max_isolated": 1,
                        "min_distinct_masks": 12},
        "renderer": "tile47-local",
        "tile47_licence": {"code": "MIT",
                           "assets_bundled": False},
        "account": None, "telemetry": None,
        "api_key": None, "remote_asset": None}
    bundle["measures"] = tile47_measure(bundle)
    bundle["outputs"] = tile47_outputs(bundle)
    compiled = _tile47_compile_bundle(bundle)
    bundle["compile_hash"] = compiled["compile_hash"]
    bundle["rendered"] = compiled
    return bundle
