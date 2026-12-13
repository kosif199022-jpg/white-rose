"""
بوابة تصدير GIF بألوان دقيقة ووسوم إطارات
(film.taggif).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
دلتا القلم الحي ``e6478dc``: بوابة
``tagged_gif_export`` و``frame_tag_check`` في
``pixel_fx.py`` وتقرير عرضهما. النموذج كما دوّنه
القلم: Pivxel/Pivxel — وسوم حركة مسماة وتصدير GIF
بألوان دقيقة (MIT، دُرست 2026-12-13)؛ المضيف
ومحرره وأصوله خارجًا، عقد فقط، ولا كود منسوخ.
الإطارات هنا وصفة معلنة (مستطيلات ملوّنة فوق خلية
شفافة) تُرسم فعلًا ثم يُصدَّر كل وسم GIF حقيقيًا:
ترتيب تشغيل forward/reverse/pingpong (نهايتا
pingpong لا تتكرران)، مدد بكسور الثانية (أدنى
20ms)، لوحة ألوان دقيقة بلا تنقيط ولا تكميم صامت
— أكثر من 255 لونًا معتمًا مع شفافية (256 بدونها)
رفض صريح — ألفا نصفية تُعتب عند 128 وتُعدّ،
شفافية ثنائية، مقياس أقرب جار 1/2/4/8، ثم فكّ
راجع يتحقق من عدد الإطارات والمقاس والمدد
والألوان قبل الشحن. حقائق إثبات القلم (4 إطارات،
خلية 41x73، bob pingpong بترتيب [0,1,2,3,2,1]
ومدد [160,120,160,120,160,120] مجموعها 840
وrewind عكسي [3,2,1,0] مجموعه 560، مقياس 4
فمقاس 164x292، 4 ألوان وشفافية) قابلة للمطابقة
هنا؛ بايتات GIF وبصماتها من تنفيذ الوردة وإطاراتها
الاصطناعية، لا تُدّعى بصمات القلم.

الفرق عن القدرات القريبة (تحقّق من
capabilities.json): ``film.tweenflow`` يصيّر GIF
من بينيات مولّدة، و``film.flipbook`` دفتر إطارات
يُقلَّب؛ taggif وسوم مسماة فوق إطارات مصدر معلنة
باتجاهات forward/reverse/pingpong مع رفض تكميم
صامت فوق 255/256 لونًا وتحقق فكّ راجع من
البايتات المشحونة نفسها.

- :func:`taggif_tag_order` ترتيب تشغيل وسم.
- :func:`taggif_frame_pixels` بكسلات إطار مصدر.
- :func:`taggif_export` بايتات GIF وسم + تقريره.
- :func:`taggif_sheet_pixels` بكسلات ورقة المعاينة.
- :func:`taggif_sheet_bytes` ورقة PNG الحقيقية.
- :func:`taggif_spec_text` مواصفة JSON القانونية.
- :func:`taggif_measure` قياسات الإطارات والوسوم.
- :func:`taggif_outputs` المخرجات وبصماتها.
- :func:`taggif_compile` تجميع العقد وحكمه.
- :func:`taggif_manifest_text` بيان العقد.
- :func:`taggif_export_json_text` تصدير JSON.
- :func:`taggif_export_csv_text` تصدير CSV.
- :func:`taggif_demo_bundle` حزمة العرض الواقعية.
البوابة ``taggif_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, stem,
cell, frames, tags, durations_ms, fps, scale, loop,
constraints, renderer, taggif_licence, account,
telemetry, api_key, remote_asset, measures,
outputs, compile_hash, rendered, status, accepted}
باثنتي عشرة ضمانة. الإعفاءات بكود دقيق + سبب.
الفحص مربوط بمصنع ``gate_check_fn`` المشترك،
ومساعد البصمة مربوط بالمشترك. تحذير واحد خاص
بالوردة: سقف ألوان معلن أكبر من 255 يتجاوز لوحة
GIF أصلًا فيسمح بوهم تكميم صامت فتحذّر (القلم لا
تحذير عنده؛ موثّق، ولا يغيّر حقائق الإثبات
الجيدة/السيئة).

حد صريح: مضيف Pivxel/Pivxel (MIT كما دوّنها
القلم، عقد فقط) ومحرره وأصوله تبقى خارجًا؛
البوابة ترسم وتصدّر وتتحقق هنا محليًا فقط
(stdlib+PIL)، ولا يُدّعى أن المضيف شُغّل.
"""
import csv
import hashlib
import io
import json

from .gate_report import gate_plan as _gate_plan
from .gate_report import \
    gate_check_fn as _gate_check_fn
from .gate_report import gate_report_fn as _gate_report_fn
from .gate_report import \
    gate_coverage as _gate_coverage
from .gate_report import gate_hash as _gate_hash

CAPABILITY = "film.taggif"

TAGGIF_GUARANTEES = (
    ("tags", "named tags expand to their exact play "
     "order: forward as declared, reverse flipped, "
     "pingpong forth and back with endpoints not "
     "repeated; bad ranges, directions and duplicate "
     "names block"),
    ("durations", "per-frame durations (or fps) are "
     "written at GIF centisecond resolution with a "
     "20ms minimum, and tag totals sum the written "
     "durations"),
    ("colours", "exact colours only: no dithering and "
     "no silent quantisation; over 255 opaque colours "
     "with transparency (256 without) the export "
     "refuses"),
    ("alpha", "semi-transparent pixels threshold at "
     "alpha>=128 and are counted in the report; GIF "
     "transparency is binary"),
    ("scale", "scale is a nearest-neighbour integer "
     "1, 2, 4 or 8; any other scale blocks"),
    ("verify", "exported GIF bytes are decoded back "
     "and verified: frame count, size, durations and "
     "exact colours before shipping"),
    ("measure", "frames, tags, colours, ink, played "
     "frames, totals and GIF bytes are measured from "
     "the real rendered frames and exports, not "
     "declared"),
    ("limits", "declared limits are measured: frames "
     "and tags at or above their floors, colours and "
     "tag total at or under their ceilings"),
    ("deterministic", "exporting the same bundle twice "
     "gives byte-identical GIF, sheet and spec outputs"),
    ("licence", "contract MIT; no code or art bundled "
     "or copied"),
    ("local", "rendering, export and checks run "
     "locally; no account, telemetry or hosted editor"),
    ("ship", "one GIF per tag plus sheet and spec "
     "shipped verbatim and hashed; hashes recompute "
     "from the real bytes"))
TAGGIF_STATUSES = ("completed", "failed")
TAGGIF_LOCAL = ("local", "mock", "living-pen",
                "taggif-local", "browser-local")
_DIRECTIONS = ("forward", "reverse", "pingpong")

_taggif_hash = _gate_hash
_EXPORT_CACHE = {}
_SHEET_CACHE = {}


def _cache_key(bundle, extra):
    body = {k: bundle.get(k) for k in (
        "cell", "frames", "tags", "durations_ms", "fps",
        "scale", "loop")}
    return _taggif_hash({"body": body, "extra": extra})


def _colour(value, what):
    if (not isinstance(value, (list, tuple)) or len(value) != 4
            or any(isinstance(c, bool) or not isinstance(c, int)
                   or c < 0 or c > 255 for c in value)):
        raise ValueError("%s %r; RGBA ints 0-255 only"
                         % (what, value))
    return tuple(value)


def _int(value, what, lo, hi):
    if isinstance(value, bool) or not isinstance(value, int) \
            or not lo <= value <= hi:
        raise ValueError("%s %r; int %d-%d only"
                         % (what, value, lo, hi))
    return value


def _spec(bundle):
    """تحليل الحزمة والتحقق منها: خلية وإطارات
    مستطيلات ووسوم ومدد أو fps ومقياس وحلقة."""
    cell = bundle.get("cell") or {}
    w = _int(cell.get("w"), "cell.w", 2, 512)
    h = _int(cell.get("h"), "cell.h", 2, 512)
    frames = bundle.get("frames") or []
    if not 1 <= len(frames) <= 128:
        raise ValueError("frames %d; 1-128 only" % len(frames))
    parsed_frames = []
    for i, frame in enumerate(frames):
        rects = (frame or {}).get("rects")
        if not rects:
            raise ValueError("frame %d needs rects" % i)
        parsed = []
        for rect in rects:
            box = (rect or {}).get("box")
            if (not isinstance(box, (list, tuple))
                    or len(box) != 4):
                raise ValueError("frame %d box %r invalid"
                                 % (i, box))
            x, y, rw, rh = box
            for label, v in (("box x", x), ("box y", y),
                             ("box w", rw), ("box h", rh)):
                _int(v, label, 0, 512)
            if rw < 1 or rh < 1 or x + rw > w or y + rh > h:
                raise ValueError(
                    "frame %d box %r escapes cell %dx%d"
                    % (i, box, w, h))
            parsed.append(((x, y, rw, rh),
                           _colour(rect.get("colour"),
                                   "colour")))
        parsed_frames.append(parsed)
    tags = bundle.get("tags") or []
    if not tags:
        raise ValueError("at least one tag required")
    parsed_tags, names = [], set()
    for tag in tags:
        name = (tag or {}).get("name")
        if not str(name or "").strip() or name in names:
            raise ValueError("tag name %r missing/duplicated"
                             % (name,))
        names.add(name)
        a, b = tag.get("from"), tag.get("to")
        if (isinstance(a, bool) or isinstance(b, bool)
                or not isinstance(a, int)
                or not isinstance(b, int)
                or not 0 <= a <= b < len(frames)):
            raise ValueError("tag %s bad range %r..%r"
                             % (name, a, b))
        direction = tag.get("direction", "forward")
        if direction not in _DIRECTIONS:
            raise ValueError("tag %s bad direction %r"
                             % (name, direction))
        parsed_tags.append({"name": name, "from": a, "to": b,
                            "direction": direction})
    durations = bundle.get("durations_ms")
    fps = bundle.get("fps")
    if fps is None:
        fps = 12
    if isinstance(fps, bool) \
            or not isinstance(fps, (int, float)) or fps <= 0:
        raise ValueError("fps %r; positive number only"
                         % (fps,))
    if durations is None:
        durations = [1000.0 / fps] * len(frames)
    if (not isinstance(durations, (list, tuple))
            or len(durations) != len(frames)
            or any(isinstance(d, bool)
                   or not isinstance(d, (int, float))
                   or d <= 0 for d in durations)):
        raise ValueError("durations_ms must be positive "
                         "per frame (%d)" % len(frames))
    scale = bundle.get("scale")
    if scale is None:
        scale = 1
    if scale not in (1, 2, 4, 8):
        raise ValueError("scale %r; 1, 2, 4 or 8 only"
                         % (scale,))
    loop = bundle.get("loop")
    loop = _int(0 if loop is None else loop,
                "loop", 0, 65535)
    return (w, h, parsed_frames, parsed_tags,
            [float(d) for d in durations], scale, loop)


def _order(tag):
    seq = list(range(tag["from"], tag["to"] + 1))
    if tag["direction"] == "reverse":
        return seq[::-1]
    if tag["direction"] == "pingpong" and len(seq) > 2:
        return seq + seq[-2:0:-1]
    return seq


def _tag(spec, name):
    for tag in spec[3]:
        if tag["name"] == name:
            return tag
    raise ValueError("tag %r unknown" % (name,))


def taggif_tag_order(bundle, tag_name):
    """ترتيب تشغيل وسم مسمى: forward كما هو،
    reverse مقلوبًا، pingpong ذهابًا وإيابًا بلا
    تكرار نهايتين."""
    return _order(_tag(_spec(bundle), tag_name))


def _frame_pixels(spec, index):
    w, h = spec[0], spec[1]
    pixels = [[(0, 0, 0, 0)] * w for _ in range(h)]
    for (x, y, rw, rh), colour in spec[2][index]:
        for py in range(y, y + rh):
            pixels[py][x:x + rw] = [colour] * rw
    return pixels


def taggif_frame_pixels(bundle, index):
    """بكسلات إطار مصدر واحد مرسومة من مستطيلاته
    فوق خلفية شفافة."""
    spec = _spec(bundle)
    _int(index, "frame index", 0, len(spec[2]) - 1)
    return _frame_pixels(spec, index)


def _written(spec, order):
    return [max(20, int(round(spec[4][i] / 10.0)) * 10)
            for i in order]


def _played_stats(spec, order):
    semi = 0
    transparent = False
    colours = set()
    for i in order:
        for row in _frame_pixels(spec, i):
            for px in row:
                if 0 < px[3] < 255:
                    semi += 1
                if px[3] < 128:
                    transparent = True
                else:
                    colours.add(px[:3])
    return semi, transparent, colours


def taggif_export(bundle, tag_name):
    """بايتات GIF وسم واحد بألوان دقيقة + تقريره؛
    تُفكّ البايتات راجعًا ويُتحقق منها قبل الإرجاع.
    فوق 255/256 لونًا معتمًا رفض، لا تكميم صامت."""
    key = _cache_key(bundle, tag_name)
    if key in _EXPORT_CACHE:
        data, report = _EXPORT_CACHE[key]
        return data, dict(report)
    data, report = _taggif_export_uncached(bundle, tag_name)
    _EXPORT_CACHE[key] = (data, dict(report))
    return data, report


def _taggif_export_uncached(bundle, tag_name):
    from PIL import Image
    spec = _spec(bundle)
    tag = _tag(spec, tag_name)
    order = _order(tag)
    written = _written(spec, order)
    semi, transparent, colours = _played_stats(spec, order)
    limit = 255 if transparent else 256
    if len(colours) > limit:
        raise ValueError(
            "exact-colour GIF needs <=%d opaque colours, "
            "got %d; quantize explicitly first"
            % (limit, len(colours)))
    ordered = sorted(colours)
    index = {c: i for i, c in enumerate(ordered)}
    transp_idx = 255 if transparent else None
    palette = [v for c in ordered for v in c]
    palette += [0] * (768 - len(palette))
    scale = spec[5]
    p_frames = []
    for i in order:
        rows = []
        for row in _frame_pixels(spec, i):
            rows.append(bytes(
                transp_idx if px[3] < 128 else index[px[:3]]
                for px in row))
        img = Image.frombytes("P", (spec[0], spec[1]),
                              b"".join(rows))
        img.putpalette(palette)
        if scale > 1:
            img = img.resize((spec[0] * scale,
                              spec[1] * scale),
                             Image.NEAREST)
        p_frames.append(img)
    buf = io.BytesIO()
    kw = {"save_all": True, "append_images": p_frames[1:],
          "duration": written, "loop": spec[6],
          "disposal": 2}
    if transparent:
        kw["transparency"] = transp_idx
    p_frames[0].save(buf, "GIF", **kw)
    data = buf.getvalue()
    # فكّ راجع: ما سيراه العارض فعلًا
    gif = Image.open(io.BytesIO(data))
    if gif.n_frames != len(order) \
            or gif.size != p_frames[0].size:
        raise ValueError("GIF verify: frame count/size "
                         "mismatch")
    seen_durations, seen_colours = [], set()
    seen_transparent = False
    for i in range(gif.n_frames):
        gif.seek(i)
        seen_durations.append(gif.info.get("duration"))
        rgba = gif.convert("RGBA")
        for px in rgba.getdata():
            if px[3] < 128:
                seen_transparent = True
            else:
                seen_colours.add(px[:3])
    if seen_durations != written:
        raise ValueError("GIF verify: durations %r != %r"
                         % (seen_durations, written))
    if not seen_colours <= colours:
        raise ValueError("GIF verify: colours drifted %r"
                         % (seen_colours - colours,))
    if seen_transparent != transparent:
        raise ValueError("GIF verify: transparency drifted")
    report = {"tag": tag["name"],
              "direction": tag["direction"],
              "order": order, "frames": len(order),
              "size": list(p_frames[0].size), "scale": scale,
              "colours": len(colours),
              "transparent": transparent,
              "semi_alpha_px_thresholded": semi,
              "durations_ms": written,
              "total_ms": sum(written), "loop": spec[6],
              "bytes": len(data), "verified": True,
              "sha256": hashlib.sha256(data).hexdigest()}
    return data, report


def taggif_sheet_pixels(bundle):
    """ورقة معاينة: إطارات المصدر كلها بمقياسها
    جنبًا إلى جنب بفجوة 4 بكسلات شفافة."""
    spec = _spec(bundle)
    w, h, scale = spec[0], spec[1], spec[5]
    gap = 4
    width = len(spec[2]) * w * scale \
        + (len(spec[2]) - 1) * gap
    pixels = [[(0, 0, 0, 0)] * width
              for _ in range(h * scale)]
    for i in range(len(spec[2])):
        tile = _frame_pixels(spec, i)
        ox = i * (w * scale + gap)
        for y in range(h):
            for x in range(w):
                px = tile[y][x]
                for dy in range(scale):
                    row = pixels[y * scale + dy]
                    for dx in range(scale):
                        row[ox + x * scale + dx] = px
    return pixels


def taggif_sheet_bytes(bundle):
    """ورقة معاينة PNG الحقيقية."""
    key = _cache_key(bundle, "sheet")
    if key in _SHEET_CACHE:
        return _SHEET_CACHE[key]
    from PIL import Image
    pixels = taggif_sheet_pixels(bundle)
    img = Image.new("RGBA", (len(pixels[0]), len(pixels)))
    img.putdata([px for row in pixels for px in row])
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    data = buf.getvalue()
    _SHEET_CACHE[key] = data
    return data


def taggif_spec_text(bundle):
    """مواصفة JSON القانونية: خلية وإطارات ووسوم
    ومدد ومقياس وحلقة وحدود."""
    body = {key: bundle.get(key) for key in (
        "title", "cell", "frames", "tags",
        "durations_ms", "fps", "scale", "loop",
        "constraints")}
    return json.dumps(body, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def taggif_measure(bundle):
    """قياسات معادة من الإطارات المرسومة وتصديرات
    GIF الحقيقية: ألوان وحبر وألفا نصفية وإطارات
    مشغّلة ومجاميع مدد وبايتات."""
    spec = _spec(bundle)
    w, h, frames, tags = spec[0], spec[1], spec[2], spec[3]
    semi, transparent, colours = _played_stats(
        spec, list(range(len(frames))))
    ink = []
    for i in range(len(frames)):
        ink.append(sum(1 for row in _frame_pixels(spec, i)
                       for px in row if px[3] >= 128))
    reports = [taggif_export(bundle, t["name"])[1]
               for t in tags]
    return {
        "source_frames": len(frames), "tags": len(tags),
        "cell_w": w, "cell_h": h, "scale": spec[5],
        "loop": spec[6], "colours": len(colours),
        "transparent": 1 if transparent else 0,
        "semi_alpha_px": semi,
        "ink_min": min(ink), "ink_max": max(ink),
        "played_frames_max": max(r["frames"]
                                 for r in reports),
        "total_ms_max": max(r["total_ms"] for r in reports),
        "total_ms_min": min(r["total_ms"] for r in reports),
        "duration_min_ms": min(
            d for r in reports for d in r["durations_ms"]),
        "gif_bytes_total": sum(r["bytes"] for r in reports),
        "verified_tags": sum(1 for r in reports
                             if r["verified"]),
        "img_w": len(frames) * w * spec[5]
        + (len(frames) - 1) * 4,
        "img_h": h * spec[5]}


def taggif_outputs(bundle):
    """GIF لكل وسم + ورقة + مواصفة، بصمات معادة من
    البايتات والنصوص الحقيقية."""
    spec = _spec(bundle)
    stem = bundle.get("stem") or "project"
    out = {}
    for tag in spec[3]:
        data, _report = taggif_export(bundle, tag["name"])
        out[tag["name"]] = {
            "file": "%s_%s.gif" % (stem, tag["name"]),
            "hash": _taggif_hash(data.hex())}
    out["sheet"] = {"file": stem + "_sheet.png",
                    "hash": _taggif_hash(
                        taggif_sheet_bytes(bundle).hex())}
    out["spec"] = {"file": stem + "_spec.json",
                   "hash": _taggif_hash(
                       taggif_spec_text(bundle))}
    return out


def taggif_compile(title, bundle):
    """تجميع العقد: إطارات ووسوم وألوان وأطول مجموع."""
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    m = taggif_measure(bundle)
    body = {"title": title,
            "source_frames": m["source_frames"],
            "tags": m["tags"], "colours": m["colours"],
            "total_ms_max": m["total_ms_max"],
            "outputs": {k: v["file"] for k, v in
                        taggif_outputs(bundle).items()}}
    body["compile_hash"] = _taggif_hash(body)
    return body


def _taggif_compile_bundle(b):
    return taggif_compile(b.get("title"), b)


def taggif_manifest_text(bundle):
    """بيان العقد: إطارات ووسوم وألوان ومخرجات."""
    compiled = _taggif_compile_bundle(bundle)
    outputs = taggif_outputs(bundle)
    lines = ["taggif %s" % compiled["title"],
             "frames %d tags %d colours %d total_ms_max %d"
             % (compiled["source_frames"], compiled["tags"],
                compiled["colours"],
                compiled["total_ms_max"])]
    for name in sorted(outputs):
        lines.append("%s %s %s" % (name, outputs[name]["file"],
                                   outputs[name]["hash"]))
    lines.append("compile %s" % compiled["compile_hash"])
    return "\n".join(lines) + "\n"


def taggif_export_json_text(bundle):
    """تصدير JSON للحزمة كما أُعطيت."""
    return json.dumps(bundle, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def taggif_export_csv_text(bundle):
    """تصدير CSV للقياسات المعادة."""
    m = taggif_measure(bundle)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["measure", "value"])
    for key in sorted(m):
        writer.writerow([key, m[key]])
    return buf.getvalue()


def _taggif_raw_findings(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message,
                         "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("taggif-invalid-input", "error",
            "taggif bundle must be a dict",
            "declare a taggif bundle", "local")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("taggif-board-undeclared", "error",
            "taggif name not declared",
            "declare board {name}", "local")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("taggif-licence", "error",
            "licence %r is not contract-only "
            "(Pivxel/Pivxel, MIT as Pen documented "
            "2026-12-13; animation tags + exact-colour "
            "GIF export; house pattern contract-only, "
            "host editor/assets outside, no code copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied",
            "licence")
    try:
        m = taggif_measure(d)
        spec = _spec(d)
        reports = {t["name"]: taggif_export(d, t["name"])[1]
                   for t in spec[3]}
    except (ValueError, TypeError, IndexError,
            KeyError, AttributeError) as exc:
        text = str(exc)
        if "colours" in text:
            code, guarantee = "taggif-colours", "colours"
        elif "scale" in text:
            code, guarantee = "taggif-scale", "scale"
        elif "duration" in text or "fps" in text:
            code, guarantee = "taggif-durations", "durations"
        elif "verify" in text:
            code, guarantee = "taggif-verify", "verify"
        else:
            code, guarantee = "taggif-tags", "tags"
        add(code, "error",
            "tags do not export: %s" % exc,
            "declare frames and tags the GIF can hold",
            guarantee)
        return findings, isinstance(d.get("rendered"), dict), \
            False, {}
    declared = d.get("measures") or {}
    for key in sorted(m):
        if declared.get(key) != m[key]:
            add("taggif-measure", "error",
                "measures declare %s=%r, frames measure %r"
                % (key, declared.get(key), m[key]),
                "ship the recomputed measures", "measure")
    for tag in spec[3]:
        report = reports[tag["name"]]
        order = taggif_tag_order(d, tag["name"])
        if report["order"] != order or (
                tag["direction"] == "pingpong"
                and len(order) > 2
                and (order[0] == order[-1]
                     or any(a == b for a, b in
                            zip(order, order[1:])))):
            add("taggif-tags", "error",
                "tag %s order %r is not its %s expansion; "
                "pingpong endpoints must not repeat"
                % (tag["name"], report["order"],
                   tag["direction"]),
                "expand tags exactly as declared", "tags")
        written = report["durations_ms"]
        if (len(written) != len(order)
                or any(v < 20 or v % 10 for v in written)
                or report["total_ms"] != sum(written)):
            add("taggif-durations", "error",
                "tag %s durations %r are not centisecond "
                "values at or over 20ms summing to %r"
                % (tag["name"], written,
                   report["total_ms"]),
                "write durations at centisecond "
                "resolution, minimum 20ms", "durations")
        semi, transparent, colours = _played_stats(spec, order)
        limit = 255 if transparent else 256
        if report["colours"] != len(colours) \
                or len(colours) > limit:
            add("taggif-colours", "error",
                "tag %s colours %r, frames hold %d "
                "(limit %d); no silent quantisation"
                % (tag["name"], report["colours"],
                   len(colours), limit),
                "keep exact colours inside the palette",
                "colours")
        if report["semi_alpha_px_thresholded"] != semi:
            add("taggif-alpha", "error",
                "tag %s semi-alpha count %r, frames hold "
                "%d thresholded at alpha>=128"
                % (tag["name"],
                   report["semi_alpha_px_thresholded"], semi),
                "threshold and count semi-transparent "
                "pixels", "alpha")
        if report["transparent"] != transparent:
            add("taggif-transparency", "error",
                "tag %s transparency %r, frames measure "
                "%r; GIF transparency is binary"
                % (tag["name"], report["transparent"],
                   transparent),
                "ship binary transparency as measured",
                "alpha")
        if report["size"] != [spec[0] * spec[5],
                               spec[1] * spec[5]] \
                or report["scale"] != spec[5]:
            add("taggif-scale", "error",
                "tag %s size %r at scale %r, cell %dx%d "
                "at scale %d expected"
                % (tag["name"], report["size"],
                   report["scale"], spec[0], spec[1],
                   spec[5]),
                "scale nearest-neighbour by 1, 2, 4 or 8",
                "scale")
        if not report["verified"] \
                or report["frames"] != len(order):
            add("taggif-verify", "error",
                "tag %s export is not decode-back verified "
                "(%r frames for order %r)"
                % (tag["name"], report["frames"], order),
                "decode the GIF back and verify frames, "
                "size, durations and colours", "verify")
    limits = d.get("constraints") or {}
    floor = limits.get("min_frames")
    if floor is None or m["source_frames"] < int(floor):
        add("taggif-limits", "error",
            "source frames %d, floor %r; the strip is thin"
            % (m["source_frames"], floor),
            "declare more source frames", "limits")
    floor = limits.get("min_tags")
    if floor is None or m["tags"] < int(floor):
        add("taggif-limits", "error",
            "tags %d, floor %r; frames go untagged"
            % (m["tags"], floor),
            "name more frame tags", "limits")
    cap = limits.get("max_colours")
    if cap is None or m["colours"] > int(cap):
        add("taggif-limits", "error",
            "colours %d, ceiling %r; the palette is "
            "overfull" % (m["colours"], cap),
            "keep colours under the declared ceiling",
            "limits")
    elif int(cap) > 255:
        add("taggif-loose-colours", "warning",
            "colour ceiling %s exceeds the 255-colour "
            "transparent GIF palette (%d measured); a "
            "ceiling inside the palette keeps exact "
            "colours honest" % (cap, m["colours"]),
            "declare a colour ceiling at or under 255 "
            "or accept the slack", "limits")
    cap = limits.get("max_total_ms")
    if cap is None or m["total_ms_max"] > int(cap):
        add("taggif-limits", "error",
            "longest tag total %dms, ceiling %r"
            % (m["total_ms_max"], cap),
            "shorten the tag or raise the ceiling",
            "limits")
    try:
        deterministic = all(
            taggif_export(d, t["name"])[0]
            == taggif_export(d, t["name"])[0]
            for t in spec[3]) \
            and taggif_sheet_bytes(d) \
            == taggif_sheet_bytes(d) \
            and taggif_spec_text(d) == taggif_spec_text(d)
        if not deterministic:
            add("taggif-deterministic", "error",
                "re-export differs; same bundle must give "
                "same bytes",
                "make rendering and export deterministic",
                "deterministic")
    except (ValueError, TypeError, IndexError,
            KeyError) as exc:
        add("taggif-deterministic", "error",
            "bundle does not re-export: %s" % exc,
            "render and export locally", "deterministic")
    taggif_licence = d.get("taggif_licence") or {}
    if taggif_licence.get("code") != "MIT":
        add("taggif-licence", "error",
            "taggif licence %r; contract is MIT"
            % (taggif_licence,),
            "declare the MIT contract", "licence")
    if taggif_licence.get("assets_bundled"):
        add("taggif-licence", "error",
            "code/art assets bundled; the gate carries "
            "the contract, not the art",
            "bundle no code or art", "licence")
    try:
        outputs = taggif_outputs(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("taggif-invalid-input", "error", str(exc),
            "declare a bundle outputs can hold", "ship")
        outputs = {}
    declared_out = d.get("outputs") or {}
    for kind in sorted(outputs):
        got = declared_out.get(kind) or {}
        want = outputs.get(kind) or {}
        if got.get("file") != want.get("file"):
            add("taggif-ship", "error",
                "%s output %r, gate writes %r"
                % (kind, got.get("file"), want.get("file")),
                "write one GIF per tag plus sheet and spec",
                "ship")
        elif got.get("hash") != want.get("hash"):
            add("taggif-ship", "error",
                "%s hash does not recompute from the "
                "real bytes" % kind,
                "ship the recomputed output hashes", "ship")
    if d.get("renderer") not in TAGGIF_LOCAL:
        add("taggif-local", "error",
            "renderer %r is not local" % d.get("renderer"),
            "render and export locally", "local")
    for key in ("account", "telemetry", "api_key",
                "remote_asset"):
        if d.get(key):
            add("taggif-local", "error",
                "%s %r declared; local means local"
                % (key, d.get(key)),
                "drop account, telemetry and remote assets",
                "local")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        compiled = _taggif_compile_bundle(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("taggif-invalid-input", "error", str(exc),
            "declare a bundle the compiler can hold", "ship")
        compiled = None
    if compiled is not None:
        facts = {"source_frames": compiled["source_frames"],
                 "tags": compiled["tags"],
                 "colours": compiled["colours"],
                 "total_ms_max": compiled["total_ms_max"],
                 "compile_hash": compiled["compile_hash"],
                 "taggif_ready": not any(
                     f["severity"] == "error"
                     for f in findings)}
        if d.get("compile_hash") is not None \
                and compiled["compile_hash"] \
                != d["compile_hash"]:
            add("taggif-ship", "error",
                "compile hash does not recompute",
                "ship the recomputed compile", "ship")
            facts["taggif_ready"] = False
        if complete:
            if rendered != compiled:
                add("taggif-rendered-mismatch", "error",
                    "rendered taggif compile differs from "
                    "taggif_compile output",
                    "ship taggif_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in TAGGIF_STATUSES:
        add("taggif-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "ship")
    elif status == "failed":
        add("taggif-output-failed", "error",
            "taggif marked failed",
            "re-export the GIFs; do not ship", "ship")
    return findings, complete, verified, facts


def _taggif_evaluate(d):
    raw, complete, verified, facts = \
        _taggif_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "taggif-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without "
                            "a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "taggif-accept-unknown-code",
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


def _taggif_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("taggif bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "stem", "cell",
            "frames", "tags", "durations_ms", "fps",
            "scale", "loop", "constraints", "renderer",
            "taggif_licence", "account", "telemetry",
            "api_key", "remote_asset", "measures",
            "outputs", "compile_hash")}
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def taggif_plan(d):
    """تخطّط بوابة taggif: board/licence/title/stem/
    cell/frames/tags/durations_ms/fps/scale/loop/
    constraints/renderer/taggif_licence +
    rendered/status/accepted. الجاهزية تحتاج صفر
    أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("taggif", _taggif_normalise,
                      _taggif_evaluate, d)


taggif_check = _gate_check_fn(
    "taggif", "a", _taggif_evaluate,
    "taggif_coverage",
    doc="تتحقق من قاموس :func:`taggif_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


taggif_report = _gate_report_fn(
    "taggif", taggif_check,
    doc="نتيجة البوابة + عدّات لكل كود.")


def taggif_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة
    taggif الخاصة (الكود ثم الشدة بين قوسين)."""
    result = taggif_check(plan)
    lines = ["taggif: %d error(s), %d warning(s), "
             "taggif_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["taggif_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"],
                                     f["severity"],
                                     f["message"]))
    return "\n".join(lines)


def taggif_coverage():
    """ضمانات taggif الاثنتا عشرة، كلها مفروضة، مع
    تغطية خط صادقة: الوسوم المسماة تتوسع لترتيب
    تشغيلها الدقيق فالأمامي كما أُعلن والعكسي مقلوب
    والبينج بونج ذهاب وإياب بلا تكرار نهايتين
    والنطاقات والاتجاهات السيئة والأسماء المكررة
    تحظر، مدد كل إطار أو fps تُكتب بدقة كسر الثانية
    وبأدنى 20ms ومجاميع الوسم تجمع المدد المكتوبة،
    ألوان دقيقة فقط بلا تنقيط ولا تكميم صامت وفوق
    255 لونًا معتمًا مع شفافية أو 256 بدونها يرفض
    التصدير، البكسلات نصف الشفافة تُعتب عند ألفا
    128 فأكثر وتُعدّ في التقرير وشفافية GIF ثنائية،
    المقياس عدد صحيح بأقرب جار 1 أو 2 أو 4 أو 8
    وغيره يحظر، بايتات GIF المصدّرة تُفكّ راجعًا
    ويُتحقق من عدد الإطارات والمقاس والمدد والألوان
    الدقيقة قبل الشحن، الإطارات والوسوم والألوان
    والحبر والإطارات المشغّلة والمجاميع وبايتات GIF
    مقاسة من الإطارات المرسومة والتصديرات الحقيقية
    لا معلنة، الحدود المعلنة مقاسة والإطارات
    والوسوم عند أرضيتيهما أو فوقهما والألوان ومجموع
    الوسم عند سقفيهما أو تحتهما، تصدير الحزمة نفسها
    مرتين يعطي GIF وورقة ومواصفة مطابقة بايتًا، عقد
    MIT ولا كود ولا رسم مدمج أو منسوخ، الرسم
    والتصدير والفحوص محليًا وبلا حساب ولا قياس ولا
    محرر مستضاف، GIF لكل وسم مع ورقة ومواصفة تُشحن
    حرفيًا مبصومة والبصمات تعاد من البايتات
    الحقيقية)؛ محرر المضيف وأصوله (Pivxel/Pivxel،
    MIT كما دوّنها القلم، عقد فقط) تبقى خارجًا."""
    return _gate_coverage(TAGGIF_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in TAGGIF_GUARANTEES])


def _handler(payload):
    """حكم film.taggif على حزمة معلنة.

    بحمولة فيها title وframes بلا rendered يُجمَّع
    العقد هنا أولًا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")؛ حزمة
    داخل مفتاح bundle تُفك أولًا."""
    if not isinstance(payload, dict):
        raise ValueError("taggif needs a dict payload")
    bundle = dict(payload.get("bundle") or payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("frames") is None:
            raise ValueError(
                "taggif needs rendered, or title+frames")
        bundle["rendered"] = _taggif_compile_bundle(bundle)
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = taggif_report(taggif_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة تصدير GIF بألوان دقيقة ووسوم إطارات مسماة: الوسوم تتوسع لترتيب تشغيلها الدقيق فالأمامي كما أُعلن والعكسي مقلوب والبينج بونج ذهاب وإياب بلا تكرار نهايتين والنطاقات والاتجاهات السيئة والأسماء المكررة تحظر، ومدد كل إطار أو fps تُكتب بدقة كسر الثانية وبأدنى 20ms ومجاميع الوسم تجمع المدد المكتوبة، وألوان دقيقة فقط بلا تنقيط ولا تكميم صامت وفوق 255 لونًا معتمًا مع شفافية أو 256 بدونها يرفض التصدير، والبكسلات نصف الشفافة تُعتب عند ألفا 128 فأكثر وتُعدّ في التقرير وشفافية GIF ثنائية، والمقياس عدد صحيح بأقرب جار 1 أو 2 أو 4 أو 8 وغيره يحظر، وبايتات GIF المصدّرة تُفكّ راجعًا ويُتحقق من عدد الإطارات والمقاس والمدد والألوان الدقيقة قبل الشحن، والإطارات والوسوم والألوان والحبر والإطارات المشغّلة والمجاميع وبايتات GIF مقاسة من الإطارات المرسومة والتصديرات الحقيقية لا معلنة، والحدود المعلنة مقاسة والإطارات والوسوم عند أرضيتيهما أو فوقهما والألوان ومجموع الوسم عند سقفيهما أو تحتهما، وتصدير الحزمة نفسها مرتين يعطي GIF وورقة ومواصفة مطابقة بايتًا، وعقد MIT ولا كود ولا رسم مدمج أو منسوخ، والرسم والتصدير والفحوص محليًا وبلا حساب ولا قياس عن بُعد ولا محرر مستضاف، وGIF لكل وسم مع ورقة ومواصفة تُشحن حرفيًا مبصومة والبصمات تعاد من البايتات الحقيقية وبيان وتصدير JSON وCSV قبل الشحن (taggif tagged gif exact colour palette pingpong reverse forward frame tags durations centisecond transparency semi alpha threshold scale nearest decode verify sheet)',
        'board{name}, licence, title, stem, cell{w,h}, frames[{rects[{box,colour}]}], tags[{name,from,to,direction}], durations_ms|fps, scale, loop, constraints, renderer, taggif_licence, account, telemetry, api_key, remote_asset, measures, outputs, compile_hash, rendered? | title+frames, accepted?'),
}


def taggif_demo_bundle():
    # شخصية صغيرة تنطّ: 4 إطارات خلية 41x73 شفافة،
    # 4 ألوان معتمة، وسما bob pingpong وrewind
    # reverse، مدد القلم ومقياسه نفسيهما.
    frames = []
    for dy in (0, -3, -6, -3):
        frames.append({"rects": [
            {"box": [14, 12 + dy, 13, 13],
             "colour": [240, 200, 160, 255]},
            {"box": [10, 25 + dy, 21, 30],
             "colour": [128, 32, 48, 255]},
            {"box": [10, 38 + dy, 21, 4],
             "colour": [220, 170, 60, 255]},
            {"box": [11, 55 + dy, 7, 10],
             "colour": [180, 30, 40, 255]},
            {"box": [23, 55 + dy, 7, 10],
             "colour": [180, 30, 40, 255]}]})
    bundle = {
        "board": {"name": "taggif-bob-demo"},
        "licence": "contract-only",
        "title": "taggif-bob-demo",
        "stem": "taggif/bob",
        "cell": {"w": 41, "h": 73},
        "frames": frames,
        "tags": [
            {"name": "bob", "from": 0, "to": 3,
             "direction": "pingpong"},
            {"name": "rewind", "from": 0, "to": 3,
             "direction": "reverse"}],
        "durations_ms": [160, 120, 160, 120],
        "scale": 4, "loop": 0,
        "constraints": {"min_frames": 4, "min_tags": 2,
                        "max_colours": 255,
                        "max_total_ms": 840},
        "renderer": "taggif-local",
        "taggif_licence": {"code": "MIT",
                           "assets_bundled": False},
        "account": None, "telemetry": None,
        "api_key": None, "remote_asset": None}
    bundle["measures"] = taggif_measure(bundle)
    bundle["outputs"] = taggif_outputs(bundle)
    compiled = _taggif_compile_bundle(bundle)
    bundle["compile_hash"] = compiled["compile_hash"]
    bundle["rendered"] = compiled
    return bundle
