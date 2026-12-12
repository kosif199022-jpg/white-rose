"""
بوابة وصفة قابلة للتحرير إلى حزمة تصدير موثّقة
(film.atlaspack).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``atlaspack`` في القلم الحي: أفكار سير عمل
مدروسة 2026-12-13 من skulitom/Pixelbolt (MIT،
175 نجمة كما دوّنها القلم، عقد فقط؛ فن بكسل
للوكلاء أولًا: وصفة JSON قابلة للتحرير بلوحات
وشبكات نصية ورموز قابلة لإعادة الاستخدام
وعمليات رسم تُجمَّع إلى ورقة سبرايت PNG شفافة،
وJSON أطلس بأسلوب TexturePacker بإزاحات قص
ومحاور ومدد إطارات ووسوم حركات، وAPNG لكل
حركة وإطارات مرقّمة؛ والتجميع مرتين يعطي
البايتات نفسها). لا كود ولا وصفة ولا عينة ولا
رسم منسوخ عدا بيانات الإثبات الاصطناعية نفسها
التي هي العقد؛ مضيفات CLI/MCP والاستوديو تبقى
خارجًا. البوابة تُنقّط الوصفة فعلًا، وتقص كل
إطار إلى حدوده المرئية، وتحزم الإطارات
المقصوصة المتماثلة مرة واحدة، وتكتب بايتات
الورقة والأطلس وAPNG، ثم تثبت الحزمة بإعادة
بناء كل إطار من الورقة+الأطلس وفك كل إطار
APNG عودة إلى بكسلات الوصفة. حقل رخصة الكود
في حزمة القلم (``licence`` قاموس) يُحمل هنا
باسم ``atlaspack_licence`` لأن ``licence`` في
نمط الوردة هو عقد النقل نفسه؛ تصدير JSON بصيغة
حزمة القلم يعيد التسمية، ولا تتغير أي بصمة
إثبات.

الفرق عن القدرات القريبة (تحقّق من
capabilities.json: لا مكافئ مسجّل):
``film.onianvil`` تستورد إطارات وتحذف تكرار
الأطلس بالهاش؛ و``render.texture_atlas`` ترصّ
sprites بـ MaxRects وتحكم على الأطلس؛
و``film.sprite_manifest`` بيان سبرايت للمشغّل؛
و``film.keeplist`` تحكم ما تفقده ورقة السبرايت
بين الإطارات؛ و``film.cosprite`` سجل كتابة
تعاونية؛ atlaspack تجمّع وصفة قابلة للتحرير
واحدة إلى ورقة مقصوصة محزومة وأطلس وAPNG
وتثبتها بإعادة البناء والفك بكسلًا ببكسل.

- :func:`atlaspack_frames` تنقيط إطارات الوصفة.
- :func:`atlaspack_pack` قص وحذف تكرار وحزم.
- :func:`atlaspack_atlas` / ``_atlas_text`` الأطلس.
- :func:`atlaspack_apng_bytes` / ``_apng_parse``.
- :func:`atlaspack_roundtrip` إعادة بناء الإطارات.
- :func:`atlaspack_measure` قياسات التجميع.
- :func:`atlaspack_project_text` مشروع JSON.
- :func:`atlaspack_png_bytes` ورقة PNG الحقيقية.
- :func:`atlaspack_outputs` المخرجات وبصماتها.
- :func:`atlaspack_compile` تجميع العقد وحكمه.
- :func:`atlaspack_manifest_text` بيان العقد.
- :func:`atlaspack_export_json_text` تصدير JSON.
- :func:`atlaspack_export_csv_text` تصدير CSV.
- :func:`atlaspack_demo_bundle` حزمة العرض.
البوابة ``atlaspack_plan/check/report/text/
coverage`` تحكم على الحزمة {board, licence,
title, stem, width, height, palette, symbols,
frames, animations, pivot, sheet, ceilings,
renderer, atlaspack_licence, account, telemetry,
api_key, remote_asset, measures, outputs,
compile_hash, rendered, status, accepted} بتسع
ضمانات. الإعفاءات بكود دقيق + سبب. الفحص مربوط
بمصنع ``gate_check_fn`` المشترك، ومساعد البصمة
مربوط بالمشترك. تحذير واحد خاص بالوردة: سقف
هدر ورقة معلن أكبر من 0.40 يترك الورقة فارغة
غالبًا فيحذّر (القلم لا تحذير عنده؛ موثّق،
ولا يغيّر حقائق الإثبات الجيدة/السيئة).

حد صريح: مضيف skulitom/Pixelbolt (MIT كما
دوّنها القلم، عقد فقط) ومضيفاته وعيناته ورسمه
تبقى خارجًا؛ البوابة تجمّع وتحزم وتحكم هنا
محليًا فقط، ولا يُدّعى أن المضيف شُغّل.
"""
import csv
import io
import json
import struct
import zlib
from fractions import Fraction

from .gate_report import gate_plan as _gate_plan
from .gate_report import \
    gate_check_fn as _gate_check_fn
from .gate_report import gate_report_fn as _gate_report_fn
from .gate_report import \
    gate_coverage as _gate_coverage
from .gate_report import gate_hash as _gate_hash

CAPABILITY = "film.atlaspack"

ATLASPACK_GUARANTEES = (
    ("recipe", "one editable recipe is the source: a "
     "palette, reusable symbol stamps, frames as text grids "
     "and/or stamp/rect operations, named animations with "
     "millisecond durations and loop counts; unknown "
     "symbols, stamps or frame names block"),
    ("trim", "every frame trims to its visible bounds and "
     "the atlas records rect, trim offset, source size and "
     "pivot, so a trimmed frame keeps its place on the "
     "canvas; an all-transparent frame blocks"),
    ("pack", "identical trimmed frames pack once and alias "
     "to the same rect; unique frames pack in declared "
     "columns with declared padding at an integer scale, "
     "and sheet waste stays under a declared ceiling"),
    ("atlas", "the atlas JSON round-trips: every frame "
     "reconstructed from the sheet PNG plus its atlas entry "
     "equals the recipe pixels exactly"),
    ("apng", "each animation exports a real APNG (acTL/"
     "fcTL/fdAT, CRCs valid) whose decoded frames, delays "
     "and loop count equal the recipe"),
    ("deterministic", "compiling the same recipe twice "
     "gives byte-identical sheet, atlas, APNG and project "
     "outputs"),
    ("licence", "contract MIT; no code, recipe or art "
     "bundled or copied"),
    ("local", "compiling and checks run locally; no "
     "account, telemetry or hosted generator"),
    ("ship", "sheet, atlas, APNGs and project shipped "
     "verbatim and hashed; hashes recompute from the real "
     "bytes"))
ATLASPACK_STATUSES = ("completed", "failed")
ATLASPACK_LOCAL = ("local", "mock", "living-pen",
                   "atlaspack-local", "browser-local")

_atlaspack_hash = _gate_hash


def _rgba(palette, sym):
    channels = list(palette[sym])
    if len(channels) not in (3, 4) or any(
            not isinstance(v, int) or isinstance(v, bool)
            or v < 0 or v > 255 for v in channels):
        raise ValueError("palette %r is not RGB/RGBA" % sym)
    return tuple(channels + [255] * (4 - len(channels)))


def _paint(canvas, grid, palette, ox, oy, what):
    for y, row in enumerate(grid):
        for x, sym in enumerate(row):
            if sym == ".":
                continue
            if sym not in palette:
                raise ValueError(
                    "%s symbol %r not in palette"
                    % (what, sym))
            px, py = ox + x, oy + y
            if not (0 <= px < len(canvas[0])
                    and 0 <= py < len(canvas)):
                raise ValueError(
                    "%s paints outside the canvas" % what)
            canvas[py][px] = _rgba(palette, sym)


def atlaspack_frames(bundle):
    """تنقيط كل إطار وصفة إلى صفوف RGBA."""
    palette = bundle.get("palette") or {}
    width = int(bundle.get("width") or 0)
    height = int(bundle.get("height") or 0)
    if width < 4 or height < 4 or not palette:
        raise ValueError("width/height/palette must declare")
    symbols = bundle.get("symbols") or {}
    frames, order = {}, []
    for spec in bundle.get("frames") or []:
        name = spec.get("name")
        if not name or name in frames:
            raise ValueError("frame name %r missing/dup"
                             % name)
        canvas = [[(0, 0, 0, 0)] * width
                  for _ in range(height)]
        if spec.get("grid"):
            grid = spec["grid"]
            if len(grid) != height or any(
                    len(r) != width for r in grid):
                raise ValueError(
                    "frame %r grid is not %dx%d"
                    % (name, width, height))
            _paint(canvas, grid, palette, 0, 0, name)
        for op in spec.get("ops") or []:
            if "stamp" in op:
                stamp = symbols.get(op["stamp"])
                if stamp is None:
                    raise ValueError(
                        "frame %r stamps unknown symbol %r"
                        % (name, op["stamp"]))
                _paint(canvas, stamp, palette,
                       int(op.get("x") or 0),
                       int(op.get("y") or 0), name)
            elif "rect" in op:
                x, y, w, h, sym = op["rect"]
                if sym not in palette:
                    raise ValueError(
                        "frame %r rect symbol %r unknown"
                        % (name, sym))
                _paint(canvas, [sym * int(w)] * int(h),
                       palette, int(x), int(y), name)
            else:
                raise ValueError(
                    "frame %r op %r unknown" % (name, op))
        if not any(px[3] for row in canvas for px in row):
            raise ValueError(
                "frame %r is all transparent" % name)
        frames[name] = canvas
        order.append(name)
    if len(order) < 2:
        raise ValueError("recipe needs >=2 frames")
    return frames, order


def _trim(canvas):
    ys = [y for y, row in enumerate(canvas)
          if any(px[3] for px in row)]
    xs = [x for row in canvas for x, px in enumerate(row)
          if px[3]]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    pixels = tuple(tuple(row[x0:x1 + 1])
                   for row in canvas[y0:y1 + 1])
    return pixels, x0, y0


def _sheet_spec(bundle):
    sheet = bundle.get("sheet") or {}
    cols = sheet.get("columns")
    pad = sheet.get("padding")
    scale = sheet.get("scale")
    for what, v, lo in (("columns", cols, 1),
                        ("padding", pad, 0),
                        ("scale", scale, 1)):
        if not isinstance(v, int) or isinstance(v, bool) \
                or v < lo:
            raise ValueError(
                "sheet %s %r; integer >= %d only"
                % (what, v, lo))
    return cols, pad, scale


def atlaspack_pack(bundle):
    """قص وحذف تكرار وحزم رفوف؛ يعيد
    (entries, tags, unique, rects, stats).

    المداخل تربط اسم الإطار بمدخل أطلس ببكسلات
    الورقة (مقيسة)؛ والإطارات المقصوصة المتماثلة
    تتشارك مستطيلًا واحدًا.
    """
    frames, order = atlaspack_frames(bundle)
    cols, pad, scale = _sheet_spec(bundle)
    width, height = bundle["width"], bundle["height"]
    pivot = bundle.get("pivot") or []
    if len(pivot) != 2 or not (0 <= pivot[0] < width
                               and 0 <= pivot[1] < height):
        raise ValueError("pivot %r outside the canvas"
                         % (pivot,))
    unique, seen, trimmed = [], {}, {}
    for name in order:
        pixels, tx, ty = _trim(frames[name])
        trimmed[name] = (pixels, tx, ty)
        if pixels not in seen:
            seen[pixels] = len(unique)
            unique.append(pixels)
    rects, x, y, row_h, sheet_w = [], pad, pad, 0, 0
    for i, pixels in enumerate(unique):
        w, h = len(pixels[0]), len(pixels)
        if i and i % cols == 0:
            x, y, row_h = pad, y + row_h + pad, 0
        rects.append((x, y, w, h))
        x += w + pad
        row_h = max(row_h, h)
        sheet_w = max(sheet_w, x)
    sheet_h = y + row_h + pad
    animations = bundle.get("animations") or {}
    if not animations:
        raise ValueError("animations must be declared")
    durations, tags = {}, {}
    for anim, spec in animations.items():
        names = spec.get("frames") or []
        if not names:
            raise ValueError(
                "animation %r has no frames" % anim)
        durs = spec.get("durations_ms")
        if durs is None:
            durs = [spec.get("duration_ms")] * len(names)
        if len(durs) != len(names):
            raise ValueError(
                "animation %r durations do not match frames"
                % anim)
        loop = spec.get("loop")
        if not isinstance(loop, int) \
                or isinstance(loop, bool) or loop < 0:
            raise ValueError(
                "animation %r loop %r; integer >=0 "
                "(0 = forever)" % (anim, loop))
        tags[anim] = {"frames": list(names), "loop": loop,
                      "durations_ms": list(durs)}
        for name, dur in zip(names, durs):
            if name not in frames:
                raise ValueError(
                    "animation %r names unknown frame %r"
                    % (anim, name))
            if not isinstance(dur, int) \
                    or isinstance(dur, bool) or dur <= 0:
                raise ValueError(
                    "animation %r duration %r ms; positive "
                    "integer only" % (anim, dur))
            if name in durations \
                    and durations[name] != dur:
                raise ValueError(
                    "frame %r has two durations" % name)
            durations[name] = dur
    entries = {}
    for name in order:
        pixels, tx, ty = trimmed[name]
        rx, ry, rw, rh = rects[seen[pixels]]
        entries[name] = {
            "frame": {"x": rx * scale, "y": ry * scale,
                      "w": rw * scale, "h": rh * scale},
            "rotated": False, "trimmed": True,
            "spriteSourceSize": {
                "x": tx * scale, "y": ty * scale,
                "w": rw * scale, "h": rh * scale},
            "sourceSize": {"w": width * scale,
                           "h": height * scale},
            "pivot": {"x": round(pivot[0] / width, 6),
                      "y": round(pivot[1] / height, 6)},
            "duration_ms": durations.get(name)}
    stats = {
        "frames": len(order), "unique": len(unique),
        "aliases": len(order) - len(unique),
        "animations": len(animations),
        "sheet_w": sheet_w * scale,
        "sheet_h": sheet_h * scale,
        "trim_saved_px": sum(
            width * height - len(t[0][0]) * len(t[0])
            for t in trimmed.values()),
        "waste_ratio": round(
            1 - sum(len(p[0]) * len(p) for p in unique)
            / (sheet_w * sheet_h), 6),
        "apng_frames": sum(len(t["frames"])
                           for t in tags.values()),
        "total_duration_ms": sum(
            sum(t["durations_ms"]) for t in tags.values()),
        "colours_used": len({px for c in frames.values()
                             for row in c for px in row
                             if px[3]}),
        "scale": scale, "columns": cols, "padding": pad}
    return entries, tags, unique, rects, stats


def atlaspack_atlas(bundle):
    """أطلس بأسلوب TexturePacker: إطارات وحركات
    وبيانات وصفية."""
    entries, tags, _u, _r, stats = atlaspack_pack(bundle)
    stem = bundle.get("stem") or "project"
    return {"frames": entries,
            "animations": tags,
            "meta": {"image": stem + "_sheet.png",
                     "size": {"w": stats["sheet_w"],
                              "h": stats["sheet_h"]},
                     "scale": str(stats["scale"])}}


def atlaspack_atlas_text(bundle):
    return json.dumps(atlaspack_atlas(bundle),
                      ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def atlaspack_png_bytes(bundle):
    """ورقة PNG الشفافة الحقيقية بمقياس أقرب جار
    صحيح."""
    from PIL import Image
    _e, _t, unique, rects, stats = atlaspack_pack(bundle)
    scale = stats["scale"]
    img = Image.new("RGBA", (stats["sheet_w"] // scale,
                             stats["sheet_h"] // scale))
    px = img.load()
    for pixels, (rx, ry, _w, _h) in zip(unique, rects):
        for dy, row in enumerate(pixels):
            for dx, colour in enumerate(row):
                px[rx + dx, ry + dy] = colour
    if scale > 1:
        img = img.resize((stats["sheet_w"],
                          stats["sheet_h"]), Image.NEAREST)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _chunk(kind, data):
    return (struct.pack(">I", len(data)) + kind + data
            + struct.pack(">I", zlib.crc32(kind + data)
                          & 0xFFFFFFFF))


def _raw_rows(canvas):
    return b"".join(b"\x00" + b"".join(
        bytes(px) for px in row) for row in canvas)


def atlaspack_apng_bytes(bundle, animation):
    """APNG حقيقي لحركة واحدة: acTL/fcTL/fdAT
    بتأخيرات الوصفة وعدد حلقاتها."""
    frames, _order = atlaspack_frames(bundle)
    _e, tags, _u, _r, _s = atlaspack_pack(bundle)
    if animation not in tags:
        raise ValueError("unknown animation %r" % animation)
    tag = tags[animation]
    width, height = bundle["width"], bundle["height"]
    out = [b"\x89PNG\r\n\x1a\n",
           _chunk(b"IHDR", struct.pack(
               ">IIBBBBB", width, height, 8, 6, 0, 0, 0)),
           _chunk(b"acTL", struct.pack(
               ">II", len(tag["frames"]), tag["loop"]))]
    seq = 0
    for i, (name, dur) in enumerate(
            zip(tag["frames"], tag["durations_ms"])):
        delay = Fraction(dur, 1000)
        out.append(_chunk(b"fcTL", struct.pack(
            ">IIIIIHHBB", seq, width, height, 0, 0,
            delay.numerator, delay.denominator, 0, 0)))
        seq += 1
        data = zlib.compress(_raw_rows(frames[name]), 9)
        if i == 0:
            out.append(_chunk(b"IDAT", data))
        else:
            out.append(_chunk(b"fdAT", struct.pack(
                ">I", seq) + data))
            seq += 1
    out.append(_chunk(b"IEND", b""))
    return b"".join(out)


def atlaspack_apng_parse(data):
    """تحليل APNG وفكه؛ يرفع عند أي قطعة فاسدة."""
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG signature")
    pos, chunks = 8, []
    while pos < len(data):
        (size,) = struct.unpack(">I", data[pos:pos + 4])
        kind = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + size]
        (crc,) = struct.unpack(
            ">I", data[pos + 8 + size:pos + 12 + size])
        if zlib.crc32(kind + body) & 0xFFFFFFFF != crc:
            raise ValueError("CRC mismatch in %r" % kind)
        chunks.append((kind, body))
        pos += 12 + size
    kinds = [k for k, _b in chunks]
    if kinds[0] != b"IHDR" or kinds[-1] != b"IEND" \
            or b"acTL" not in kinds:
        raise ValueError("APNG chunk order %r" % kinds)
    width, height = struct.unpack(
        ">II", chunks[0][1][:8])
    num_frames, plays = struct.unpack(
        ">II", dict(chunks)[b"acTL"])
    delays, seqs, images = [], [], []
    pending = None
    for kind, body in chunks:
        if kind == b"fcTL":
            seq, w, h, _x, _y, num, den, _d, _b = \
                struct.unpack(">IIIIIHHBB", body)
            if (w, h) != (width, height):
                raise ValueError("fcTL size differs")
            seqs.append(seq)
            delays.append(round(num * 1000 / den))
            pending = []
            images.append(pending)
        elif kind == b"IDAT":
            pending.append(body)
        elif kind == b"fdAT":
            (seq,) = struct.unpack(">I", body[:4])
            seqs.append(seq)
            pending.append(body[4:])
    if seqs != list(range(len(seqs))):
        raise ValueError("sequence numbers %r" % seqs)
    if len(images) != num_frames:
        raise ValueError("acTL frames %d, decoded %d"
                         % (num_frames, len(images)))
    decoded = []
    for parts in images:
        raw = zlib.decompress(b"".join(parts))
        stride = 1 + width * 4
        if len(raw) != stride * height:
            raise ValueError("decoded frame size differs")
        rows = []
        for y in range(height):
            line = raw[y * stride:(y + 1) * stride]
            if line[0] != 0:
                raise ValueError("unexpected PNG filter")
            rows.append(tuple(
                tuple(line[1 + x * 4:5 + x * 4])
                for x in range(width)))
        decoded.append(tuple(rows))
    return {"width": width, "height": height,
            "plays": plays, "delays_ms": delays,
            "frames": decoded}


def atlaspack_roundtrip(bundle):
    """إعادة بناء كل إطار من الورقة+الأطلس؛ عدّ
    المطابق تمامًا."""
    from PIL import Image
    frames, order = atlaspack_frames(bundle)
    entries, _t, _u, _r, stats = atlaspack_pack(bundle)
    scale = stats["scale"]
    sheet = Image.open(io.BytesIO(
        atlaspack_png_bytes(bundle))).convert("RGBA")
    exact = 0
    for name in order:
        entry = entries[name]
        rect, src = entry["frame"], entry["spriteSourceSize"]
        canvas = [[(0, 0, 0, 0)] * bundle["width"]
                  for _ in range(bundle["height"])]
        for dy in range(rect["h"] // scale):
            for dx in range(rect["w"] // scale):
                canvas[src["y"] // scale + dy][
                    src["x"] // scale + dx] = sheet.getpixel(
                        (rect["x"] + dx * scale,
                         rect["y"] + dy * scale))
        if [tuple(r) for r in canvas] == \
                [tuple(r) for r in frames[name]]:
            exact += 1
    return exact


def atlaspack_measure(bundle):
    """قياسات التجميع المعادة من الحزم وإعادة
    البناء وفك APNG نفسها."""
    _e, tags, _u, _r, stats = atlaspack_pack(bundle)
    frames, _o = atlaspack_frames(bundle)
    stats["roundtrip_exact"] = atlaspack_roundtrip(bundle)
    apng_exact = 0
    for anim, tag in tags.items():
        parsed = atlaspack_apng_parse(
            atlaspack_apng_bytes(bundle, anim))
        if parsed["plays"] != tag["loop"] or \
                parsed["delays_ms"] != tag["durations_ms"]:
            raise ValueError(
                "APNG %r timing does not round-trip" % anim)
        for name, decoded in zip(tag["frames"],
                                 parsed["frames"]):
            if decoded == tuple(
                    tuple(r) for r in frames[name]):
                apng_exact += 1
    stats["apng_exact"] = apng_exact
    return stats


def atlaspack_project_text(bundle):
    """مشروع JSON القانوني: الوصفة القابلة
    للتحرير نفسها."""
    body = {key: bundle.get(key) for key in (
        "title", "width", "height", "palette", "symbols",
        "frames", "animations", "pivot", "sheet")}
    return json.dumps(body, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def atlaspack_outputs(bundle):
    """ورقة + أطلس + مشروع + APNG لكل حركة،
    بصمات معادة من البايتات والنص الحقيقيين."""
    stem = bundle.get("stem") or "project"
    out = {
        "sheet": {"file": stem + "_sheet.png",
                  "hash": _atlaspack_hash(
                      atlaspack_png_bytes(bundle).hex())},
        "atlas": {"file": stem + "_atlas.json",
                  "hash": _atlaspack_hash(
                      atlaspack_atlas_text(bundle))},
        "project": {"file": stem + "_project.json",
                    "hash": _atlaspack_hash(
                        atlaspack_project_text(bundle))}}
    for anim in sorted(bundle.get("animations") or {}):
        out["apng_" + anim] = {
            "file": "%s_%s.apng" % (stem, anim),
            "hash": _atlaspack_hash(atlaspack_apng_bytes(
                bundle, anim).hex())}
    return out


def atlaspack_compile(title, bundle):
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    m = atlaspack_measure(bundle)
    body = {"title": title, "frames": m["frames"],
            "unique": m["unique"], "aliases": m["aliases"],
            "sheet_w": m["sheet_w"], "sheet_h": m["sheet_h"],
            "outputs": {k: v["file"] for k, v in
                        atlaspack_outputs(bundle).items()}}
    body["compile_hash"] = _atlaspack_hash(body)
    return body


def _atlaspack_compile_bundle(b):
    return atlaspack_compile(b.get("title"), b)


def atlaspack_manifest_text(bundle):
    compiled = _atlaspack_compile_bundle(bundle)
    outputs = atlaspack_outputs(bundle)
    lines = ["atlaspack %s" % compiled["title"],
             "frames %d unique %d aliases %d sheet %dx%d"
             % (compiled["frames"], compiled["unique"],
                compiled["aliases"], compiled["sheet_w"],
                compiled["sheet_h"])]
    for name in sorted(outputs):
        lines.append("%s %s %s" % (name,
                                   outputs[name]["file"],
                                   outputs[name]["hash"]))
    lines.append("compile %s" % compiled["compile_hash"])
    return "\n".join(lines) + "\n"


def atlaspack_export_json_text(bundle):
    """تصدير JSON بصيغة حزمة القلم: حزمة الوردة
    تُجرَّد من board/rendered/status/accepted
    ويُعاد تسمية atlaspack_licence إلى licence،
    فتطابق بصمة القلم؛ وحزمة بصيغة القلم أصلًا
    تُصدَّر كما هي."""
    body = dict(bundle)
    if "atlaspack_licence" in body:
        for key in ("board", "rendered", "status",
                    "accepted"):
            body.pop(key, None)
        body["licence"] = body.pop("atlaspack_licence")
    return json.dumps(body, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def atlaspack_export_csv_text(bundle):
    m = atlaspack_measure(bundle)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["measure", "value"])
    for key in sorted(m):
        writer.writerow([key, m[key]])
    return buf.getvalue()


def _atlaspack_raw_findings(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message,
                         "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("atlaspack-invalid-input", "error",
            "atlaspack bundle must be a dict",
            "declare an atlaspack bundle", "local")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("atlaspack-board-undeclared", "error",
            "atlaspack name not declared",
            "declare board {name}", "local")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("atlaspack-licence", "error",
            "licence %r is not contract-only "
            "(skulitom/Pixelbolt, MIT as Pen documented "
            "2026-12-13; one editable recipe compiles "
            "to sheet, atlas and APNGs; house pattern "
            "contract-only, host code/recipes/art "
            "outside, no code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied",
            "licence")
    try:
        m = atlaspack_measure(d)
    except (ValueError, TypeError, IndexError,
            KeyError) as exc:
        text = str(exc)
        if "all transparent" in text:
            code, guarantee = "atlaspack-trim", "trim"
        elif text.startswith("sheet ") \
                or "pivot" in text:
            code, guarantee = "atlaspack-pack", "pack"
        else:
            code, guarantee = "atlaspack-recipe", "recipe"
        add(code, "error",
            "recipe does not compile: %s" % exc,
            "declare a recipe the compiler can hold",
            guarantee)
        return findings, isinstance(d.get("rendered"), dict), \
            False, {}
    declared = d.get("measures") or {}
    for key in sorted(m):
        if declared.get(key) != m[key]:
            if key == "roundtrip_exact":
                code, guarantee = "atlaspack-atlas", "atlas"
            elif key == "apng_exact":
                code, guarantee = "atlaspack-apng", "apng"
            else:
                code, guarantee = \
                    "atlaspack-recipe", "recipe"
            add(code, "error",
                "measures declare %s=%r, compiler "
                "measures %r" % (key, declared.get(key),
                                 m[key]),
                "ship the recomputed measures", guarantee)
    ceilings = d.get("ceilings") or {}
    cap = ceilings.get("max_waste_ratio")
    if cap is None or m["waste_ratio"] > float(cap):
        add("atlaspack-pack", "error",
            "sheet waste %.3f, ceiling %r; pack "
            "tighter or trim more" % (m["waste_ratio"], cap),
            "pack tighter or trim more", "pack")
    elif float(cap) > 0.40:
        add("atlaspack-loose-waste", "warning",
            "waste ceiling %s leaves the sheet mostly "
            "empty; a tight pack wastes little" % (cap,),
            "declare a waste ceiling at or under 0.40 "
            "or accept the empty sheet", "pack")
    if m["roundtrip_exact"] != m["frames"]:
        add("atlaspack-atlas", "error",
            "only %d/%d frames reconstruct from "
            "sheet+atlas" % (m["roundtrip_exact"],
                             m["frames"]),
            "make sheet+atlas reconstruct every frame",
            "atlas")
    if m["apng_exact"] != m["apng_frames"]:
        add("atlaspack-apng", "error",
            "only %d/%d APNG frames decode to the "
            "recipe pixels" % (m["apng_exact"],
                               m["apng_frames"]),
            "make every APNG frame decode to the recipe",
            "apng")
    try:
        if atlaspack_png_bytes(d) != atlaspack_png_bytes(d) \
                or atlaspack_atlas_text(d) != \
                atlaspack_atlas_text(d):
            add("atlaspack-deterministic", "error",
                "re-compile differs; same recipe must "
                "give same bytes",
                "make compiling deterministic",
                "deterministic")
    except (ValueError, TypeError, IndexError,
            KeyError) as exc:
        add("atlaspack-deterministic", "error",
            "sheet does not re-compile: %s" % exc,
            "compile the sheet locally", "deterministic")
    atlaspack_licence = d.get("atlaspack_licence") or {}
    if atlaspack_licence.get("code") != "MIT":
        add("atlaspack-licence", "error",
            "atlaspack licence %r; contract is MIT"
            % (atlaspack_licence,),
            "declare the MIT contract", "licence")
    if atlaspack_licence.get("assets_bundled"):
        add("atlaspack-licence", "error",
            "code/art assets bundled; the gate carries "
            "the contract, not the art",
            "bundle no code, recipe or art",
            "licence")
    try:
        outputs = atlaspack_outputs(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("atlaspack-invalid-input", "error", str(exc),
            "declare a bundle outputs can hold", "ship")
        outputs = {}
    declared_out = d.get("outputs") or {}
    for name in sorted(outputs):
        got = declared_out.get(name) or {}
        want = outputs[name]
        if got.get("file") != want["file"]:
            add("atlaspack-ship", "error",
                "%s output %r, gate writes %r"
                % (name, got.get("file"), want["file"]),
                "write sheet, atlas, APNGs and project",
                "ship")
        elif got.get("hash") != want["hash"]:
            add("atlaspack-ship", "error",
                "%s hash does not recompute from the "
                "real bytes" % name,
                "ship the recomputed output hashes", "ship")
    if d.get("renderer") not in ATLASPACK_LOCAL:
        add("atlaspack-local", "error",
            "renderer %r is not local" % d.get("renderer"),
            "compile locally", "local")
    for key in ("account", "telemetry", "api_key",
                "remote_asset"):
        if d.get(key):
            add("atlaspack-local", "error",
                "%s %r declared; local means local"
                % (key, d.get(key)),
                "drop account, telemetry and remote assets",
                "local")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        compiled = _atlaspack_compile_bundle(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("atlaspack-invalid-input", "error", str(exc),
            "declare a bundle the compiler can hold", "ship")
        compiled = None
    if compiled is not None:
        facts = {"frames": compiled["frames"],
                 "unique": compiled["unique"],
                 "aliases": compiled["aliases"],
                 "sheet_w": compiled["sheet_w"],
                 "sheet_h": compiled["sheet_h"],
                 "compile_hash": compiled["compile_hash"],
                 "atlaspack_ready": not any(
                     f["severity"] == "error"
                     for f in findings)}
        if d.get("compile_hash") is not None \
                and compiled["compile_hash"] \
                != d["compile_hash"]:
            add("atlaspack-ship", "error",
                "compile hash does not recompute",
                "ship the recomputed compile", "ship")
            facts["atlaspack_ready"] = False
        if complete:
            if rendered != compiled:
                add("atlaspack-rendered-mismatch", "error",
                    "rendered atlaspack compile differs "
                    "from atlaspack_compile output",
                    "ship atlaspack_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in ATLASPACK_STATUSES:
        add("atlaspack-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "ship")
    elif status == "failed":
        add("atlaspack-output-failed", "error",
            "atlaspack marked failed",
            "recompile the recipe; do not ship", "ship")
    return findings, complete, verified, facts


def _atlaspack_evaluate(d):
    raw, complete, verified, facts = \
        _atlaspack_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "atlaspack-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without "
                            "a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "atlaspack-accept-unknown-code",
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


def _atlaspack_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("atlaspack bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "stem",
            "width", "height", "palette", "symbols",
            "frames", "animations", "pivot", "sheet",
            "ceilings", "renderer", "atlaspack_licence",
            "account", "telemetry", "api_key",
            "remote_asset", "measures", "outputs",
            "compile_hash")}
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def atlaspack_plan(d):
    """تخطّط بوابة atlaspack: board/licence/title/
    stem/width/height/palette/symbols/frames/
    animations/pivot/sheet/ceilings/renderer/
    atlaspack_licence + rendered/status/accepted.
    الجاهزية تحتاج صفر أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("atlaspack", _atlaspack_normalise,
                      _atlaspack_evaluate, d)


atlaspack_check = _gate_check_fn(
    "atlaspack", "an", _atlaspack_evaluate,
    "atlaspack_coverage",
    doc="تتحقق من قاموس :func:`atlaspack_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


atlaspack_report = _gate_report_fn(
    "atlaspack", atlaspack_check,
    doc="نتيجة البوابة + عدّات لكل كود.")


def atlaspack_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة
    atlaspack الخاصة (الكود ثم الشدة بين قوسين)."""
    result = atlaspack_check(plan)
    lines = ["atlaspack: %d error(s), %d warning(s), "
             "atlaspack_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["atlaspack_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"],
                                     f["severity"],
                                     f["message"]))
    return "\n".join(lines)


def atlaspack_coverage():
    """ضمانات atlaspack التسع، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تعيد الحساب
    بنفسها (وصفة قابلة للتحرير واحدة مصدرًا بلوحة
    ورموز ختم قابلة لإعادة الاستخدام وإطارات
    شبكات نصية و/أو عمليات ختم/مستطيل وحركات
    مسماة بمدد ميلي ثانية وأعداد حلقات ورموز أو
    أختام أو أسماء إطارات مجهولة تحظر، كل إطار
    يقص إلى حدوده المرئية والأطلس يسجل المستطيل
    وإزاحة القص ومقاس المصدر والمحور فيحتفظ
    الإطار المقصوص بمكانه على اللوحة وإطار شفاف
    كليًا يحظر، الإطارات المقصوصة المتماثلة
    تحزم مرة وتتشارك المستطيل والفريدة تحزم
    بأعمدة معلنة وحشو معلن بمقياس صحيح وهدر
    الورقة تحت سقف معلن، JSON الأطلس يدور
    عودة وكل إطار معاد بناؤه من PNG الورقة
    ومدخل أطلسه يساوي بكسلات الوصفة تمامًا،
    كل حركة تصدّر APNG حقيقيًا acTL/fcTL/fdAT
    بـ CRC صالحة وإطاراته المفكوكة وتأخيراته
    وعدد حلقاته تساوي الوصفة، تجميع الوصفة
    نفسها مرتين يعطي ورقة وأطلسًا وAPNG ومشروعًا
    مطابقة بايتًا، عقد MIT ولا كود ولا وصفة ولا
    رسم مدمج أو منسوخ، تجميع وفحوص محليًا وبلا
    حساب ولا قياس ولا مولّد مستضاف)؛ مضيفات
    المضيف وعيناته ورسمه (skulitom/Pixelbolt،
    MIT كما دوّنها القلم، عقد فقط) تبقى خارجًا."""
    return _gate_coverage(ATLASPACK_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in ATLASPACK_GUARANTEES])


def _handler(payload):
    """حكم film.atlaspack على حزمة معلنة.

    بحمولة فيها title وframes بلا rendered يُجمَّع
    العقد هنا أولًا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")؛ حزمة
    داخل مفتاح bundle تُفك أولًا."""
    if not isinstance(payload, dict):
        raise ValueError("atlaspack needs a dict payload")
    bundle = dict(payload.get("bundle") or payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("frames") is None:
            raise ValueError(
                "atlaspack needs rendered, or title+frames")
        bundle["rendered"] = _atlaspack_compile_bundle(bundle)
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = atlaspack_report(atlaspack_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة وصفة قابلة للتحرير إلى حزمة تصدير موثّقة: وصفة قابلة للتحرير واحدة مصدرًا بلوحة ورموز ختم قابلة لإعادة الاستخدام وإطارات شبكات نصية و/أو عمليات ختم ومستطيل وحركات مسماة بمدد ميلي ثانية وأعداد حلقات ورموز أو أختام أو أسماء إطارات مجهولة تحظر، وكل إطار يقص إلى حدوده المرئية والأطلس يسجل المستطيل وإزاحة القص ومقاس المصدر والمحور وإطار شفاف كليًا يحظر، والإطارات المقصوصة المتماثلة تحزم مرة وتتشارك المستطيل والفريدة تحزم بأعمدة وحشو معلنين بمقياس صحيح وهدر الورقة تحت سقف معلن، وJSON الأطلس يدور عودة وكل إطار معاد بناؤه من ورقة PNG ومدخل أطلسه يساوي بكسلات الوصفة تمامًا، وكل حركة تصدّر APNG حقيقيًا بإطارات مفكوكة وتأخيرات وعدد حلقات تساوي الوصفة، وتجميع الوصفة نفسها مرتين مطابقة بايتًا، وعقد MIT ولا كود ولا وصفة ولا رسم مدمج أو منسوخ، وتجميع وفحوص محليًا وبلا حساب ولا قياس عن بُعد ولا مولّد مستضاف، والورقة والأطلس وAPNG والمشروع تُشحن حرفيًا مبصومة وبصماتها تعاد من البايتات الحقيقية وورقة PNG وبيان وتصدير JSON وCSV قبل الشحن (atlaspack recipe palette stamp trim pack alias atlas apng deterministic waste pivot sprite sheet)',
        'board{name}, licence, title, stem, width, height, palette, symbols, frames, animations, pivot, sheet, ceilings, renderer, atlaspack_licence, account, telemetry, api_key, remote_asset, measures, outputs, compile_hash, rendered? | title+frames, accepted?'),
}


def atlaspack_demo_bundle():
    # فانوس ميناء: ختم جسم واحد قابل لإعادة
    # الاستخدام، ولهب يخمل (الإطار 2 يكرر الإطار
    # 0 فيتشارك المستطيل في الورقة) ويتوهج؛
    # حركتان موسومتان.
    lantern = [
        "....KKKK....",
        "...K....K...",
        "..KKKKKKKK..",
        "..K......K..",
        "..K......K..",
        "..K......K..",
        "..K......K..",
        "..K......K..",
        "..KKKKKKKK..",
        "...K....K...",
        "..KKKKKKKK.."]

    def frame(name, flame, glow):
        ops = [{"stamp": "lantern", "x": 2, "y": 2}]
        ops += [{"rect": r} for r in flame]
        ops += [{"rect": [x, y, 1, 1, "G"]}
                for x, y in glow]
        return {"name": name, "ops": ops}

    bundle = {
        "board": {"name": "atlaspack-harbour-lantern-demo"},
        "licence": "contract-only",
        "title": "atlaspack-harbour-lantern-demo",
        "stem": "atlaspack/harbour-lantern",
        "width": 16, "height": 16,
        "palette": {"K": [36, 30, 26, 255],
                    "F": [246, 166, 44, 255],
                    "Y": [255, 226, 140, 255],
                    "G": [255, 244, 200, 160]},
        "symbols": {"lantern": lantern},
        "frames": [
            frame("idle0",
                  [[7, 8, 2, 3, "F"], [7, 7, 2, 1, "Y"]],
                  [(3, 7), (12, 7)]),
            frame("idle1",
                  [[7, 7, 2, 4, "F"], [7, 6, 2, 1, "Y"]],
                  [(3, 6), (12, 6), (3, 9), (12, 9)]),
            frame("idle2",
                  [[7, 8, 2, 3, "F"], [7, 7, 2, 1, "Y"]],
                  [(3, 7), (12, 7)]),
            frame("flare0",
                  [[6, 6, 4, 5, "F"], [7, 5, 2, 2, "Y"]],
                  [(2, 5), (13, 5), (2, 10), (13, 10)]),
            frame("flare1",
                  [[6, 5, 4, 6, "F"], [7, 4, 2, 2, "Y"]],
                  [(1, 4), (14, 4), (1, 11), (14, 11),
                   (7, 1), (8, 1)]),
            frame("flare2",
                  [[7, 7, 2, 4, "F"], [7, 6, 2, 1, "Y"]],
                  [(3, 6), (12, 6)])],
        "animations": {
            "idle": {"frames": ["idle0", "idle1", "idle2"],
                     "durations_ms": [160, 160, 320],
                     "loop": 0},
            "flare": {"frames": ["flare0", "flare1",
                                 "flare2"],
                      "durations_ms": [80, 80, 240],
                      "loop": 2}},
        "pivot": [8, 14],
        "sheet": {"columns": 3, "padding": 1, "scale": 4},
        "ceilings": {"max_waste_ratio": 0.35},
        "renderer": "atlaspack-local",
        "atlaspack_licence": {"code": "MIT",
                              "assets_bundled": False},
        "account": None, "telemetry": None,
        "api_key": None, "remote_asset": None}
    bundle["measures"] = atlaspack_measure(bundle)
    bundle["outputs"] = atlaspack_outputs(bundle)
    compiled = _atlaspack_compile_bundle(bundle)
    bundle["compile_hash"] = compiled["compile_hash"]
    bundle["rendered"] = compiled
    return bundle
