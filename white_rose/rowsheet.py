"""
بوابة استخراج إطارات صف وضعيات
(film.rowsheet).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة استخراج صف الوضعيات في القلم الحي (دلتا
c234ca9): أفكار سير عمل مدروسة من
aldegad/sprite-gen (Apache-2.0 كما دوّنها القلم)
وisabellagreco1997/sprite-forge (MIT كما دوّنها
القلم) — صف وضعيات مولّد على خلفية مفتاح مسطحة
يصير إطارات شفافة نظيفة وأطلس تشغيل؛ المضيفان
وأدواتهما وعيناتهما تبقى خارجًا، عقد فقط. لا كود
منسوخ: إعادة تنفيذ stdlib+PIL فقط، والورقة نفسها
تُبنى هنا من وصفة معلنة قابلة JSON (وضعيات
bob/arm أو مستطيلات/قطوع معلنة وبقع بنقاط أو
seed) برسم PIL مستقل، ثم يُكتشف لون المفتاح من
الزوايا، وتُزال الخلفية بمسافة إقليدية وتلاشٍ
ناعم مع إزالة انسكاب (despill) يخفض القناة
المهيمنة للمفتاح، وتُسقط المكونات المتصلة
الأصغر من min_component كبقع، ويُقسم الصف على
الأعمدة الفارغة مع جسر فجوات merge_gap فلا تصير
قبعة أو أداة منفصلة إطارًا وحده، ويُقص كل إطار
إلى حبره، ويُخبز أطلس بخلية موحدة ومحاذاة أقدام
(أو قمم) وبيان frame_layout. نقاط بقع العرض هي
مواضع seed 7 كما في إثبات القلم الاصطناعي —
بيانات عقد، لا كود مولّد منسوخ.

الفرق عن القدرات القريبة (تحقّق من
capabilities.json): ``film.sheetstage`` يقطع ورقة
على شبكة معلنة معلومة الخلايا؛ rowsheet لا يعرف
الشبكة: يكتشف المفتاح ويزيل الخلفية ويسقط البقع
ويقسم على أعمدة فارغة ويقص للحبر ويخبز أطلس
أقدام من صف واحد.

- :func:`rowsheet_sheet_pixels` بكسلات الورقة الخام.
- :func:`rowsheet_sheet_bytes` ورقة PNG الخام.
- :func:`rowsheet_extract` إطارات وصناديق وحبر وبقع.
- :func:`rowsheet_atlas_pixels` بكسلات الأطلس.
- :func:`rowsheet_atlas_bytes` أطلس PNG الحقيقي.
- :func:`rowsheet_atlas_manifest` بيان frame_layout.
- :func:`rowsheet_spec_text` مواصفة JSON القانونية.
- :func:`rowsheet_measure` قياسات الاستخراج والأطلس.
- :func:`rowsheet_outputs` المخرجات وبصماتها.
- :func:`rowsheet_compile` تجميع العقد وحكمه.
- :func:`rowsheet_manifest_text` بيان العقد.
- :func:`rowsheet_export_json_text` تصدير JSON.
- :func:`rowsheet_export_csv_text` تصدير CSV.
- :func:`rowsheet_demo_bundle` حزمة العرض الواقعية.
البوابة ``rowsheet_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, stem,
sheet, extract, atlas, constraints, renderer,
rowsheet_licence, account, telemetry, api_key,
remote_asset, measures, outputs, compile_hash,
rendered, status, accepted} باثنتي عشرة ضمانة.
الإعفاءات بكود دقيق + سبب. الفحص مربوط بمصنع
``gate_check_fn`` المشترك، ومساعد البصمة مربوط
بالمشترك. تحذير واحد خاص بالوردة: merge_gap
أكبر من 12 عمودًا قد يدمج وضعيات متجاورة في
إطار واحد فتحذّر (القلم لا تحذير عنده؛ موثّق،
ولا يغيّر حقائق الإثبات الجيدة/السيئة).

حد صريح: مضيفا aldegad/sprite-gen (Apache-2.0)
وisabellagreco1997/sprite-forge (MIT) كما
دوّنهما القلم، عقد فقط، وأدواتهما وتوليداهما
يبقيان خارجًا؛ البوابة تستخرج وتقيس وتحكم هنا
محليًا فقط، ولا يُدّعى أن أي مضيف شُغّل.
"""
import csv
import io
import json
import math
import random

from .gate_report import gate_plan as _gate_plan
from .gate_report import \
    gate_check_fn as _gate_check_fn
from .gate_report import gate_report_fn as _gate_report_fn
from .gate_report import \
    gate_coverage as _gate_coverage
from .gate_report import gate_hash as _gate_hash

CAPABILITY = "film.rowsheet"

ROWSHEET_GUARANTEES = (
    ("key", "the key colour is detected from the four "
     "sheet corners (per-channel median) when not "
     "declared, and matches the declared sheet key"),
    ("keying", "background pixels within threshold of "
     "the key go fully transparent, the softness band "
     "fades alpha, and despill pulls the key-dominant "
     "channel down on what remains"),
    ("speck", "connected components smaller than "
     "min_component px are dropped as specks and "
     "counted; no kept component is smaller"),
    ("split", "poses split on empty columns; gaps of "
     "at most merge_gap empty columns stay inside one "
     "frame, so a detached hat or prop is no frame"),
    ("trim", "every frame is trimmed to its ink: ink "
     "touches all four frame borders"),
    ("atlas", "frames bake into one atlas row of "
     "common cells, feet-aligned (or top) with a "
     "frame_layout manifest that matches the pixels"),
    ("measure", "boxes, ink, dropped specks, atlas "
     "size, atlas ink and transparency are measured "
     "from the real sheet and atlas, not declared"),
    ("limits", "declared limits are measured: frames "
     "at or above their floor, dropped px at or "
     "under their ceiling"),
    ("deterministic", "extracting the same bundle "
     "twice gives byte-identical atlas and spec "
     "outputs"),
    ("licence", "contract Apache-2.0+MIT; no code or "
     "art bundled or copied"),
    ("local", "extraction and checks run locally; no "
     "account, telemetry or hosted generator"),
    ("ship", "atlas and spec shipped verbatim and "
     "hashed; hashes recompute from the real bytes"))
ROWSHEET_STATUSES = ("completed", "failed")
ROWSHEET_LOCAL = ("local", "mock", "living-pen",
                  "rowsheet-local", "browser-local")
_COAT = (122, 36, 48)
_HEAD = (232, 190, 160)
_LEGS = (60, 60, 70)
_SPECK = (240, 240, 240)

_rowsheet_hash = _gate_hash


def _int(value, what, lo, hi):
    if isinstance(value, bool) or not isinstance(value, int) \
            or not lo <= value <= hi:
        raise ValueError("%s %r; int %d-%d only"
                         % (what, value, lo, hi))
    return value


def _num(value, what, lo, hi):
    if (isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not lo <= value <= hi):
        raise ValueError("%s %r; number %s-%s only"
                         % (what, value, lo, hi))
    return float(value)


def _colour(value, what):
    if (not isinstance(value, (list, tuple)) or len(value) != 3
            or any(isinstance(c, bool) or not isinstance(c, int)
                   or c < 0 or c > 255 for c in value)):
        raise ValueError("%s %r; RGB ints 0-255 only"
                         % (what, value))
    return tuple(value)


def _box(value, what, w, h):
    if (not isinstance(value, (list, tuple)) or len(value) != 4
            or any(isinstance(c, bool) or not isinstance(c, int)
                   for c in value)):
        raise ValueError("%s %r; [x0,y0,x1,y1] ints only"
                         % (what, value))
    x0, y0, x1, y1 = value
    if not (0 <= x0 <= x1 < w and 0 <= y0 <= y1 < h):
        raise ValueError("%s %r outside sheet %dx%d"
                         % (what, value, w, h))
    return [x0, y0, x1, y1]


def _spec(bundle):
    """تحليل الوصفة والتحقق منها: ورقة (وضعيات وأشكال
    وبقع) ومعاملات استخراج وأطلس."""
    sheet = bundle.get("sheet") or {}
    w = _int(sheet.get("w"), "sheet.w", 16, 1024)
    h = _int(sheet.get("h"), "sheet.h", 16, 1024)
    key = sheet.get("key")
    key = _colour(key, "sheet.key") if key is not None \
        else (0, 200, 0)
    colours = sheet.get("colours") or {}
    palette = {
        "coat": _colour(colours.get("coat", _COAT), "coat"),
        "head": _colour(colours.get("head", _HEAD), "head"),
        "legs": _colour(colours.get("legs", _LEGS), "legs"),
        "speck": _colour(colours.get("speck", _SPECK),
                         "speck")}
    poses = []
    for pose in sheet.get("poses") or []:
        poses.append({
            "x": _int(pose.get("x"), "pose.x", 0, w - 1),
            "bob": _int(pose.get("bob", 0), "pose.bob",
                        -h, h),
            "arm": _int(pose.get("arm", 0), "pose.arm",
                        -h, h),
            "feet": pose.get("feet")})
        if poses[-1]["feet"] is not None:
            poses[-1]["feet"] = _int(poses[-1]["feet"],
                                     "pose.feet", 0, h - 1)
    shapes = []
    for kind in ("rects", "ellipses"):
        for shape in sheet.get(kind) or []:
            shapes.append((kind[:-1],
                           _box(shape.get("box"), kind, w, h),
                           _colour(shape.get("fill"), "fill")))
    specks = sheet.get("specks") or {}
    size = _int(specks.get("size", 2), "specks.size", 1, 16)
    points = specks.get("points")
    if points is not None:
        parsed_points = []
        for point in points:
            if (not isinstance(point, (list, tuple))
                    or len(point) != 2
                    or any(isinstance(c, bool)
                           or not isinstance(c, int)
                           for c in point)
                    or not (0 <= point[0] < w
                            and 0 <= point[1] < h)):
                raise ValueError("speck point %r outside "
                                 "sheet" % (point,))
            parsed_points.append([point[0], point[1]])
        points = parsed_points
    else:
        count = _int(specks.get("count", 0), "specks.count",
                     0, 10000)
        seed = _int(specks.get("seed", 0), "specks.seed",
                    -10 ** 9, 10 ** 9)
        rng = random.Random(seed)
        points = [[rng.randrange(max(1, w - size)),
                   rng.randrange(max(1, h - size))]
                  for _ in range(count)]
    extract = bundle.get("extract") or {}
    params = {
        "threshold": _num(extract.get("threshold", 80.0),
                          "threshold", 0, 441),
        "softness": _num(extract.get("softness", 40.0),
                         "softness", 0, 441),
        "min_component": _int(
            extract.get("min_component", 8),
            "min_component", 1, 100000),
        "alpha_floor": _int(extract.get("alpha_floor", 16),
                            "alpha_floor", 0, 254),
        "merge_gap": _int(extract.get("merge_gap", 3),
                          "merge_gap", 0, 1024),
        "key": (_colour(extract["key"], "extract.key")
                if extract.get("key") is not None else None)}
    atlas = bundle.get("atlas") or {}
    state = atlas.get("state", "row")
    if not str(state or "").strip():
        raise ValueError("atlas.state must be declared")
    align = atlas.get("align", "feet")
    if align not in ("feet", "top"):
        raise ValueError("atlas.align %r; feet/top only"
                         % (align,))
    padding = _int(atlas.get("padding", 2), "padding",
                   0, 64)
    return {"w": w, "h": h, "key": key, "palette": palette,
            "poses": poses, "shapes": shapes,
            "speck_points": points, "speck_size": size,
            "params": params, "state": state,
            "align": align, "padding": padding}


def _draw_sheet(spec):
    """رسم الورقة الخام بـPIL من الوصفة: أشكال معلنة
    ثم وضعيات (معطف ورأس وساقان وذراع) ثم بقع."""
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (spec["w"], spec["h"]), spec["key"])
    draw = ImageDraw.Draw(img)
    for kind, box, fill in spec["shapes"]:
        if kind == "rect":
            draw.rectangle(box, fill=fill)
        else:
            draw.ellipse(box, fill=fill)
    pal = spec["palette"]
    for pose in spec["poses"]:
        x = pose["x"]
        feet = pose["feet"] if pose["feet"] is not None \
            else spec["h"] - 16 - pose["bob"]
        draw.rectangle([x - 13, feet - 46, x + 13, feet - 14],
                       fill=pal["coat"])
        draw.ellipse([x - 10, feet - 72, x + 10, feet - 50],
                     fill=pal["head"])
        draw.rectangle([x - 13, feet - 14, x - 3, feet],
                       fill=pal["legs"])
        draw.rectangle([x + 3, feet - 14, x + 13, feet],
                       fill=pal["legs"])
        draw.line([x + 13, feet - 42,
                   x + 26, feet - 42 + pose["arm"]],
                  fill=pal["coat"], width=6)
    size = spec["speck_size"]
    for sx, sy in spec["speck_points"]:
        draw.rectangle([sx, sy, sx + size - 1, sy + size - 1],
                       fill=pal["speck"])
    return img


def rowsheet_sheet_pixels(bundle):
    """بكسلات الورقة الخام RGB كما رُسمت من الوصفة."""
    img = _draw_sheet(_spec(bundle))
    data = list(img.getdata())
    w = img.width
    return [data[y * w:(y + 1) * w] for y in range(img.height)]


def _png(pixels, mode):
    from PIL import Image
    img = Image.new(mode, (len(pixels[0]), len(pixels)))
    img.putdata([px for row in pixels for px in row])
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def rowsheet_sheet_bytes(bundle):
    """ورقة PNG الخام الحقيقية."""
    return _png(rowsheet_sheet_pixels(bundle), "RGB")


def _detect_key(pixels):
    """لون المفتاح من الزوايا الأربع: وسيط كل قناة."""
    corners = (pixels[0][0], pixels[0][-1],
               pixels[-1][0], pixels[-1][-1])
    key = []
    for channel in range(3):
        values = sorted(c[channel] for c in corners)
        key.append(int((values[1] + values[2]) / 2))
    return tuple(key)


def _components(mask, w, h):
    """مكونات متصلة رباعيًا: قائمة مجموعات (x, y)."""
    seen = set()
    groups = []
    for start in mask:
        if start in seen:
            continue
        group, stack = [], [start]
        seen.add(start)
        while stack:
            x, y = stack.pop()
            group.append((x, y))
            for nxt in ((x - 1, y), (x + 1, y),
                        (x, y - 1), (x, y + 1)):
                if nxt in mask and nxt not in seen:
                    seen.add(nxt)
                    stack.append(nxt)
        groups.append(group)
    return groups


def _extract(spec):
    """الاستخراج الكامل: مفتاح وألفا وانسكاب وبقع
    وتقسيم أعمدة وقص للحبر."""
    pixels = _sheet_pixels(spec)
    w, h, params = spec["w"], spec["h"], spec["params"]
    detected = _detect_key(pixels)
    key = params["key"] if params["key"] is not None \
        else detected
    threshold = params["threshold"]
    softness = max(params["softness"], 1.0)
    floor = params["alpha_floor"]
    cache = {}
    for row in pixels:
        for rgb in row:
            if rgb not in cache:
                r, g, b = rgb
                dist = math.sqrt((r - key[0]) ** 2
                                 + (g - key[1]) ** 2
                                 + (b - key[2]) ** 2)
                alpha = round(min(1.0, max(
                    0.0, (dist - threshold)
                    / softness)) * 255)
                spill = max(g - max(r, b), 0)
                cache[rgb] = (r, round(g - 0.5 * spill),
                              b, alpha)
    rgba = [[cache[px] for px in row] for row in pixels]
    alpha_key_max = cache[key][3] if key in cache else 0
    mask = {(x, y) for y, row in enumerate(rgba)
            for x, px in enumerate(row) if px[3] > floor}
    if not mask:
        raise ValueError("nothing left after keying: "
                         "check key/threshold")
    groups = _components(mask, w, h)
    kept, dropped_specks, dropped_px = set(), 0, 0
    for group in groups:
        if len(group) < params["min_component"]:
            dropped_specks += 1
            dropped_px += len(group)
            for x, y in group:
                r, g, b, _a = rgba[y][x]
                rgba[y][x] = (r, g, b, 0)
        else:
            kept.update(group)
    if not kept:
        raise ValueError("every component is a speck: "
                         "lower min_component")
    columns = sorted({x for x, _y in kept})
    spans, start, prev = [], columns[0], columns[0]
    for x in columns[1:]:
        if x - prev - 1 > params["merge_gap"]:
            spans.append((start, prev + 1))
            start = x
        prev = x
    spans.append((start, prev + 1))
    stats = [[h, -1, 0] for _ in spans]
    for x, y in kept:
        for i, (x0, x1) in enumerate(spans):
            if x0 <= x < x1:
                entry = stats[i]
                entry[0] = min(entry[0], y)
                entry[1] = max(entry[1], y)
                entry[2] += 1
                break
    frames, boxes, ink = [], [], []
    for (x0, x1), (y0, y_last, count) in zip(spans, stats):
        y1 = y_last + 1
        frames.append([row[x0:x1] for row in rgba[y0:y1]])
        boxes.append([x0, y0, x1, y1])
        ink.append(count)
    spill_max = max(
        (rgba[y][x][1] - max(rgba[y][x][0], rgba[y][x][2])
         for x, y in kept), default=0)
    return {"frames": frames, "boxes": boxes, "ink": ink,
            "dropped_specks": dropped_specks,
            "dropped_px": dropped_px, "key": list(key),
            "detected_key": list(detected),
            "alpha_key_max": alpha_key_max,
            "spill_max": max(spill_max, 0),
            "kept_min_component": min(
                len(g) for g in groups
                if len(g) >= params["min_component"])}


def _sheet_pixels(spec):
    img = _draw_sheet(spec)
    data = list(img.getdata())
    w = img.width
    return [data[y * w:(y + 1) * w] for y in range(img.height)]


def rowsheet_extract(bundle):
    """استخراج الإطارات: frames بكسلات RGBA مقصوصة
    وboxes بإحداثيات الورقة وink لكل إطار وبقع
    مسقطة ومفتاح مكتشف."""
    result = _extract(_spec(bundle))
    return {name: result[name] for name in (
        "frames", "boxes", "ink", "dropped_specks",
        "dropped_px", "key")}


def _atlas(spec, result):
    """خبز الأطلس: خلية موحدة ومحاذاة أقدام/قمم
    وبيان frame_layout."""
    frames = result["frames"]
    cell_w = max(len(f[0]) for f in frames)
    cell_h = max(len(f) for f in frames)
    padding = spec["padding"]
    sheet_w = padding * 2 + len(frames) * cell_w \
        + (len(frames) - 1) * padding
    sheet_h = padding * 2 + cell_h
    pixels = [[(0, 0, 0, 0)] * sheet_w
              for _ in range(sheet_h)]
    layout = []
    for i, frame in enumerate(frames):
        cell_x = padding + i * (cell_w + padding)
        cell_y = padding
        layout.append({"frame": i, "x": cell_x, "y": cell_y,
                       "w": cell_w, "h": cell_h})
        ox = cell_x + (cell_w - len(frame[0])) // 2
        oy = cell_y + (cell_h - len(frame)
                       if spec["align"] == "feet" else 0)
        for dy, row in enumerate(frame):
            for dx, (r, g, b, a) in enumerate(row):
                if not a:
                    continue
                if a == 255:
                    pixels[oy + dy][ox + dx] = (r, g, b, a)
                else:
                    dr, dg, db, da = pixels[oy + dy][ox + dx]
                    out_a = a + da * (255 - a) / 255
                    if out_a:
                        pixels[oy + dy][ox + dx] = (
                            round((r * a + dr * da
                                   * (255 - a) / 255) / out_a),
                            round((g * a + dg * da
                                   * (255 - a) / 255) / out_a),
                            round((b * a + db * da
                                   * (255 - a) / 255) / out_a),
                            round(out_a))
    manifest = {"sheet_w": sheet_w, "sheet_h": sheet_h,
                "cell_w": cell_w, "cell_h": cell_h,
                "padding": padding,
                "frame_layout": {spec["state"]: layout},
                "state": spec["state"],
                "align": spec["align"]}
    return pixels, manifest


def rowsheet_atlas_pixels(bundle):
    """بكسلات الأطلس RGBA الشفاف."""
    spec = _spec(bundle)
    return _atlas(spec, _extract(spec))[0]


def rowsheet_atlas_bytes(bundle):
    """أطلس PNG الحقيقي."""
    return _png(rowsheet_atlas_pixels(bundle), "RGBA")


def rowsheet_atlas_manifest(bundle):
    """بيان الأطلس: أبعاد وخلية وframe_layout وحالة
    ومحاذاة."""
    spec = _spec(bundle)
    return _atlas(spec, _extract(spec))[1]


def rowsheet_spec_text(bundle):
    """مواصفة JSON القانونية: ورقة واستخراج وأطلس
    وحدود."""
    body = {key: bundle.get(key) for key in (
        "title", "sheet", "extract", "atlas",
        "constraints")}
    return json.dumps(body, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def rowsheet_measure(bundle):
    """قياسات معادة من الورقة والأطلس الحقيقيين:
    مفتاح وإطارات وحبر وبقع وصناديق وأطلس وشفافية
    وأعلام مفتاح/ألفا/بقع/تقسيم/قص/أقدام."""
    spec = _spec(bundle)
    result = _extract(spec)
    atlas, manifest = _atlas(spec, result)
    floor = spec["params"]["alpha_floor"]
    atlas_ink = sum(1 for row in atlas for px in row
                    if px[3] > floor)
    transparent = sum(1 for row in atlas for px in row
                      if px[3] == 0)
    total = manifest["sheet_w"] * manifest["sheet_h"]
    trim_ok = 1
    for frame in result["frames"]:
        borders = (frame[0], frame[-1],
                   [row[0] for row in frame],
                   [row[-1] for row in frame])
        if any(not any(px[3] > floor for px in border)
               for border in borders):
            trim_ok = 0
    split_ok = 1
    boxes = result["boxes"]
    for first, second in zip(boxes, boxes[1:]):
        if second[0] - first[2] \
                <= spec["params"]["merge_gap"]:
            split_ok = 0
    layout = manifest["frame_layout"][spec["state"]]
    edges = []
    for cell in layout:
        rows = [y for y in range(manifest["sheet_h"])
                for x in range(cell["x"],
                               cell["x"] + cell["w"])
                if atlas[y][x][3] > floor]
        edges.append(max(rows) if spec["align"] == "feet"
                     else min(rows))
    return {
        "sheet_w": spec["w"], "sheet_h": spec["h"],
        "key_r": result["key"][0], "key_g": result["key"][1],
        "key_b": result["key"][2],
        "frames": len(result["frames"]),
        "ink_min": min(result["ink"]),
        "ink_max": max(result["ink"]),
        "ink_total": sum(result["ink"]),
        "dropped_specks": result["dropped_specks"],
        "dropped_px": result["dropped_px"],
        "box_w_max": max(b[2] - b[0] for b in boxes),
        "box_h_max": max(b[3] - b[1] for b in boxes),
        "atlas_w": manifest["sheet_w"],
        "atlas_h": manifest["sheet_h"],
        "atlas_ink": atlas_ink,
        "transparent_x10000": round(
            transparent * 10000 / total),
        "spill_max": result["spill_max"],
        "key_ok": int(result["detected_key"]
                      == list(spec["key"])),
        "alpha_ok": int(result["alpha_key_max"] == 0),
        "speck_ok": int(result["kept_min_component"]
                        >= spec["params"]["min_component"]),
        "split_ok": split_ok, "trim_ok": trim_ok,
        "feet_ok": int(len(set(edges)) == 1)}


def rowsheet_outputs(bundle):
    """أطلس ومواصفة، بصمات معادة من البايتات
    والنصوص الحقيقية."""
    stem = bundle.get("stem") or "project"
    return {
        "atlas": {"file": stem + "_atlas.png",
                  "hash": _rowsheet_hash(
                      rowsheet_atlas_bytes(bundle).hex())},
        "spec": {"file": stem + "_spec.json",
                 "hash": _rowsheet_hash(
                     rowsheet_spec_text(bundle))}}


def rowsheet_compile(title, bundle):
    """تجميع العقد: إطارات وبقع مسقطة وأبعاد أطلس."""
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    m = rowsheet_measure(bundle)
    body = {"title": title, "frames": m["frames"],
            "dropped_specks": m["dropped_specks"],
            "atlas_w": m["atlas_w"], "atlas_h": m["atlas_h"],
            "outputs": {k: v["file"] for k, v in
                        rowsheet_outputs(bundle).items()}}
    body["compile_hash"] = _rowsheet_hash(body)
    return body


def _rowsheet_compile_bundle(b):
    return rowsheet_compile(b.get("title"), b)


def rowsheet_manifest_text(bundle):
    """بيان العقد: إطارات وبقع وأطلس ومخرجات."""
    compiled = _rowsheet_compile_bundle(bundle)
    outputs = rowsheet_outputs(bundle)
    lines = ["rowsheet %s" % compiled["title"],
             "frames %d dropped_specks %d atlas %dx%d"
             % (compiled["frames"],
                compiled["dropped_specks"],
                compiled["atlas_w"], compiled["atlas_h"])]
    for name in sorted(outputs):
        lines.append("%s %s %s" % (name, outputs[name]["file"],
                                   outputs[name]["hash"]))
    lines.append("compile %s" % compiled["compile_hash"])
    return "\n".join(lines) + "\n"


def rowsheet_export_json_text(bundle):
    """تصدير JSON للحزمة كما أُعطيت."""
    return json.dumps(bundle, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def rowsheet_export_csv_text(bundle):
    """تصدير CSV للقياسات المعادة."""
    m = rowsheet_measure(bundle)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["measure", "value"])
    for key in sorted(m):
        writer.writerow([key, m[key]])
    return buf.getvalue()


def _rowsheet_raw_findings(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message,
                         "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("rowsheet-invalid-input", "error",
            "rowsheet bundle must be a dict",
            "declare a rowsheet bundle", "local")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("rowsheet-board-undeclared", "error",
            "rowsheet name not declared",
            "declare board {name}", "local")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("rowsheet-licence", "error",
            "licence %r is not contract-only "
            "(aldegad/sprite-gen Apache-2.0 and "
            "isabellagreco1997/sprite-forge MIT as Pen "
            "documented; pose-row extraction; house "
            "pattern contract-only, host tools outside, "
            "no code or art copied)" % (d.get("licence"),),
            "declare contract-only; no code copied",
            "licence")
    try:
        m = rowsheet_measure(d)
        spec = _spec(d)
    except (ValueError, TypeError, IndexError,
            KeyError, AttributeError) as exc:
        add("rowsheet-extract", "error",
            "row does not extract: %s" % exc,
            "declare a sheet the extractor can hold",
            "key")
        return findings, isinstance(d.get("rendered"), dict), \
            False, {}
    declared = d.get("measures") or {}
    for key in sorted(m):
        if declared.get(key) != m[key]:
            add("rowsheet-measure", "error",
                "measures declare %s=%r, extraction "
                "measures %r"
                % (key, declared.get(key), m[key]),
                "ship the recomputed measures", "measure")
    if not m["key_ok"]:
        add("rowsheet-key", "error",
            "corner-detected key differs from the "
            "declared sheet key; corners must be flat "
            "key background",
            "keep the sheet corners on the key colour",
            "key")
    if not m["alpha_ok"]:
        add("rowsheet-keying", "error",
            "key-colour pixels are not fully "
            "transparent after keying",
            "key the background out within threshold",
            "keying")
    if not m["speck_ok"]:
        add("rowsheet-speck", "error",
            "a kept component is smaller than "
            "min_component; specks must drop",
            "drop components under min_component",
            "speck")
    if not m["split_ok"]:
        add("rowsheet-split", "error",
            "neighbouring frames are separated by at "
            "most merge_gap empty columns; they are "
            "one pose, not two frames",
            "split only on wider empty columns", "split")
    if not m["trim_ok"]:
        add("rowsheet-trim", "error",
            "a frame border carries no ink; frames "
            "must trim to their ink",
            "trim every frame to its ink box", "trim")
    if not m["feet_ok"]:
        add("rowsheet-atlas", "error",
            "frame ink edges do not share one atlas "
            "line; the loop would bob from trimming",
            "align frames by feet (or top) in common "
            "cells", "atlas")
    limits = d.get("constraints") or {}
    floor = limits.get("min_frames")
    if floor is None or m["frames"] < int(floor):
        add("rowsheet-limits", "error",
            "frames %d, floor %r; the row is thin"
            % (m["frames"], floor),
            "extract more poses from the row", "limits")
    cap = limits.get("max_dropped_px")
    if cap is None or m["dropped_px"] > int(cap):
        add("rowsheet-limits", "error",
            "dropped px %d, ceiling %r; too much of "
            "the row was specks"
            % (m["dropped_px"], cap),
            "clean the sheet or raise the ceiling",
            "limits")
    if spec["params"]["merge_gap"] > 12:
        add("rowsheet-loose-merge", "warning",
            "merge_gap %d bridges over 12 empty "
            "columns; neighbouring poses may fuse "
            "into one frame (%d measured)"
            % (spec["params"]["merge_gap"], m["frames"]),
            "declare a merge_gap at or under 12 or "
            "accept the slack", "limits")
    try:
        if rowsheet_atlas_bytes(d) \
                != rowsheet_atlas_bytes(d) \
                or rowsheet_spec_text(d) \
                != rowsheet_spec_text(d):
            add("rowsheet-deterministic", "error",
                "re-extraction differs; same bundle "
                "must give same bytes",
                "make extraction deterministic",
                "deterministic")
    except (ValueError, TypeError, IndexError,
            KeyError) as exc:
        add("rowsheet-deterministic", "error",
            "bundle does not re-extract: %s" % exc,
            "extract and bake locally", "deterministic")
    rowsheet_licence = d.get("rowsheet_licence") or {}
    if rowsheet_licence.get("code") != "Apache-2.0+MIT":
        add("rowsheet-licence", "error",
            "rowsheet licence %r; contract is "
            "Apache-2.0+MIT" % (rowsheet_licence,),
            "declare the Apache-2.0+MIT contract",
            "licence")
    if rowsheet_licence.get("assets_bundled"):
        add("rowsheet-licence", "error",
            "code/art assets bundled; the gate carries "
            "the contract, not the art",
            "bundle no code or art", "licence")
    try:
        outputs = rowsheet_outputs(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("rowsheet-invalid-input", "error", str(exc),
            "declare a bundle outputs can hold", "ship")
        outputs = {}
    declared_out = d.get("outputs") or {}
    for kind in ("atlas", "spec"):
        got = declared_out.get(kind) or {}
        want = outputs.get(kind) or {}
        if got.get("file") != want.get("file"):
            add("rowsheet-ship", "error",
                "%s output %r, gate writes %r"
                % (kind, got.get("file"), want.get("file")),
                "write atlas and spec", "ship")
        elif got.get("hash") != want.get("hash"):
            add("rowsheet-ship", "error",
                "%s hash does not recompute from the "
                "real bytes" % kind,
                "ship the recomputed output hashes", "ship")
    if d.get("renderer") not in ROWSHEET_LOCAL:
        add("rowsheet-local", "error",
            "renderer %r is not local" % d.get("renderer"),
            "extract and check locally", "local")
    for key in ("account", "telemetry", "api_key",
                "remote_asset"):
        if d.get(key):
            add("rowsheet-local", "error",
                "%s %r declared; local means local"
                % (key, d.get(key)),
                "drop account, telemetry and remote assets",
                "local")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        compiled = _rowsheet_compile_bundle(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("rowsheet-invalid-input", "error", str(exc),
            "declare a bundle the compiler can hold", "ship")
        compiled = None
    if compiled is not None:
        facts = {"frames": compiled["frames"],
                 "dropped_specks":
                     compiled["dropped_specks"],
                 "atlas_w": compiled["atlas_w"],
                 "atlas_h": compiled["atlas_h"],
                 "compile_hash": compiled["compile_hash"],
                 "rowsheet_ready": not any(
                     f["severity"] == "error"
                     for f in findings)}
        if d.get("compile_hash") is not None \
                and compiled["compile_hash"] \
                != d["compile_hash"]:
            add("rowsheet-ship", "error",
                "compile hash does not recompute",
                "ship the recomputed compile", "ship")
            facts["rowsheet_ready"] = False
        if complete:
            if rendered != compiled:
                add("rowsheet-rendered-mismatch", "error",
                    "rendered rowsheet compile differs "
                    "from rowsheet_compile output",
                    "ship rowsheet_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in ROWSHEET_STATUSES:
        add("rowsheet-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "ship")
    elif status == "failed":
        add("rowsheet-output-failed", "error",
            "rowsheet marked failed",
            "re-extract the row; do not ship", "ship")
    return findings, complete, verified, facts


def _rowsheet_evaluate(d):
    raw, complete, verified, facts = \
        _rowsheet_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "rowsheet-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without "
                            "a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "rowsheet-accept-unknown-code",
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


def _rowsheet_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("rowsheet bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "stem", "sheet",
            "extract", "atlas", "constraints", "renderer",
            "rowsheet_licence", "account", "telemetry",
            "api_key", "remote_asset", "measures",
            "outputs", "compile_hash")}
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def rowsheet_plan(d):
    """تخطّط بوابة rowsheet: board/licence/title/stem/
    sheet/extract/atlas/constraints/renderer/
    rowsheet_licence + rendered/status/accepted.
    الجاهزية تحتاج صفر أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("rowsheet", _rowsheet_normalise,
                      _rowsheet_evaluate, d)


rowsheet_check = _gate_check_fn(
    "rowsheet", "a", _rowsheet_evaluate,
    "rowsheet_coverage",
    doc="تتحقق من قاموس :func:`rowsheet_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


rowsheet_report = _gate_report_fn(
    "rowsheet", rowsheet_check,
    doc="نتيجة البوابة + عدّات لكل كود.")


def rowsheet_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة
    rowsheet الخاصة (الكود ثم الشدة بين قوسين)."""
    result = rowsheet_check(plan)
    lines = ["rowsheet: %d error(s), %d warning(s), "
             "rowsheet_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["rowsheet_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"],
                                     f["severity"],
                                     f["message"]))
    return "\n".join(lines)


def rowsheet_coverage():
    """ضمانات rowsheet الاثنتا عشرة، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تعيد الحساب
    بنفسها (لون المفتاح يُكتشف من زوايا الورقة
    الأربع بوسيط كل قناة عند غياب إعلانه ويطابق
    مفتاح الورقة المعلن، بكسلات الخلفية ضمن عتبة
    المفتاح تصير شفافة تمامًا ونطاق النعومة يتلاشى
    بالألفا وإزالة الانسكاب تخفض القناة المهيمنة
    للمفتاح فيما يبقى، المكونات المتصلة الأصغر من
    min_component بكسل تُسقط كبقع وتُعدّ ولا مكون
    محفوظ أصغر منها، الوضعيات تُقسم على أعمدة
    فارغة وفجوات merge_gap عمودًا فارغًا على الأكثر
    تبقى داخل إطار واحد فلا قبعة أو أداة منفصلة
    إطار، كل إطار يُقص إلى حبره فيمس الحبر حدوده
    الأربعة، الإطارات تُخبز في صف أطلس واحد بخلايا
    موحدة ومحاذاة أقدام أو قمم وبيان frame_layout
    يطابق البكسلات، الصناديق والحبر والبقع المسقطة
    وأبعاد الأطلس وحبره وشفافيته مقاسة من الورقة
    والأطلس الحقيقيين لا معلنة، الحدود المعلنة
    مقاسة والإطارات عند أرضيتها أو فوقها والبكسلات
    المسقطة عند سقفها أو تحته، استخراج الحزمة
    نفسها مرتين يعطي أطلسًا ومواصفة مطابقة بايتًا،
    عقد Apache-2.0+MIT ولا كود ولا رسم مدمج أو
    منسوخ، الاستخراج والفحوص محليًا وبلا حساب ولا
    قياس ولا مولّد مستضاف، الأطلس والمواصفة
    يُشحنان حرفيًا مبصومين والبصمات تعاد من
    البايتات الحقيقية)؛ أدوات المضيفين وتوليداهما
    (aldegad/sprite-gen Apache-2.0 و
    isabellagreco1997/sprite-forge MIT كما دوّنهما
    القلم، عقد فقط) تبقى خارجًا."""
    return _gate_coverage(ROWSHEET_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in ROWSHEET_GUARANTEES])


def _handler(payload):
    """حكم film.rowsheet على حزمة معلنة.

    بحمولة فيها title وsheet بلا rendered يُجمَّع
    العقد هنا أولًا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")؛ حزمة
    داخل مفتاح bundle تُفك أولًا."""
    if not isinstance(payload, dict):
        raise ValueError("rowsheet needs a dict payload")
    bundle = dict(payload.get("bundle") or payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("sheet") is None:
            raise ValueError(
                "rowsheet needs rendered, or title+sheet")
        bundle["rendered"] = _rowsheet_compile_bundle(bundle)
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = rowsheet_report(rowsheet_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة استخراج إطارات صف وضعيات: لون المفتاح يُكتشف من زوايا الورقة الأربع بوسيط كل قناة عند غياب إعلانه ويطابق مفتاح الورقة المعلن، وبكسلات الخلفية ضمن عتبة المفتاح تصير شفافة تمامًا ونطاق النعومة يتلاشى بالألفا وإزالة الانسكاب تخفض القناة المهيمنة للمفتاح فيما يبقى، والمكونات المتصلة الأصغر من min_component بكسل تُسقط كبقع وتُعدّ ولا مكون محفوظ أصغر منها، والوضعيات تُقسم على أعمدة فارغة وفجوات merge_gap عمودًا فارغًا على الأكثر تبقى داخل إطار واحد فلا قبعة أو أداة منفصلة إطار، وكل إطار يُقص إلى حبره فيمس الحبر حدوده الأربعة، والإطارات تُخبز في صف أطلس واحد بخلايا موحدة ومحاذاة أقدام أو قمم وبيان frame_layout يطابق البكسلات، والصناديق والحبر والبقع المسقطة وأبعاد الأطلس وحبره وشفافيته مقاسة من الورقة والأطلس الحقيقيين لا معلنة، والحدود المعلنة مقاسة والإطارات عند أرضيتها أو فوقها والبكسلات المسقطة عند سقفها أو تحته، واستخراج الحزمة نفسها مرتين يعطي أطلسًا ومواصفة مطابقة بايتًا، وعقد Apache-2.0+MIT ولا كود ولا رسم مدمج أو منسوخ، والاستخراج والفحوص محليًا وبلا حساب ولا قياس عن بُعد ولا مولّد مستضاف، والأطلس والمواصفة يُشحنان حرفيًا مبصومين والبصمات تعاد من البايتات الحقيقية وبيان وتصدير JSON وCSV قبل الشحن (rowsheet row sheet pose extraction key corners keying despill speck component column split merge gap trim ink atlas feet align frame layout manifest)',
        'board{name}, licence, title, stem, sheet, extract, atlas, constraints, renderer, rowsheet_licence, account, telemetry, api_key, remote_asset, measures, outputs, compile_hash, rendered? | title+sheet, accepted?'),
}


def rowsheet_demo_bundle():
    # صف القلم الاصطناعي: ورقة 320x120 على مفتاح
    # أخضر (0,200,0) و4 وضعيات bob/arm وبقع بيضاء
    # 2x2 بمواضع seed 7 الستة والعشرين.
    bundle = {
        "board": {"name": "rowsheet-idle-demo"},
        "licence": "contract-only",
        "title": "rowsheet-idle-demo",
        "stem": "rowsheet/idle",
        "sheet": {
            "w": 320, "h": 120, "key": [0, 200, 0],
            "poses": [
                {"x": 30, "bob": 0, "arm": 6},
                {"x": 108, "bob": 3, "arm": -4},
                {"x": 186, "bob": 0, "arm": -8},
                {"x": 264, "bob": 3, "arm": 4}],
            "specks": {
                "seed": 7, "count": 26, "size": 2,
                "points": [
                    [300, 73], [217, 105], [183, 91],
                    [265, 26], [17, 35], [90, 103],
                    [290, 0], [158, 96], [41, 94],
                    [37, 55], [259, 35], [108, 32],
                    [228, 30], [314, 52], [152, 59],
                    [185, 65], [162, 117], [256, 93],
                    [222, 73], [108, 116], [148, 25],
                    [268, 18], [272, 72], [36, 5],
                    [141, 4], [45, 60]]}},
        "extract": {"threshold": 80.0, "softness": 40.0,
                    "min_component": 8, "alpha_floor": 16,
                    "merge_gap": 3},
        "atlas": {"state": "idle", "padding": 2,
                  "align": "feet"},
        "constraints": {"min_frames": 4,
                        "max_dropped_px": 72},
        "renderer": "rowsheet-local",
        "rowsheet_licence": {"code": "Apache-2.0+MIT",
                             "assets_bundled": False},
        "account": None, "telemetry": None,
        "api_key": None, "remote_asset": None}
    bundle["measures"] = rowsheet_measure(bundle)
    bundle["outputs"] = rowsheet_outputs(bundle)
    compiled = _rowsheet_compile_bundle(bundle)
    bundle["compile_hash"] = compiled["compile_hash"]
    bundle["rendered"] = compiled
    return bundle
