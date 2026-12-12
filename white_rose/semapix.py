"""
بوابة مصدر بكسل بمناطق دلالية مسماة
(film.semapix).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``semapix`` في القلم الحي: أفكار سير عمل
مدروسة 2026-12-13 من scbrown/pixelsrc (MIT كما
دوّنها القلم من قوائم الويب، 9 نجوم، عقد فقط؛
صيغة نصية دلالية مقروءة لفن البكسل: تيار JSONL
من سجلات لوحات وسبرايتات، ومناطق مسماة تُرسم
خطوطًا وملء مضلعات بدل شبكات hex، وسجلات
لوحات/سبرايتات، ونمطا تحليل متساهل وصارم،
وتجميع إلى PNG بمقياس أقرب جار صحيح). لا كود
ولا نص ولا عينة صيغة ولا رسم منسوخ عدا بيانات
الإثبات الاصطناعية نفسها التي هي العقد. البوابة
تحلّل التيار فعلًا إلى سجلات، وتحل لوحة كل
سبرايت، وتُرسّم كل منطقة (ملء مضلع باحتواء
مركز البكسل، وخط بقطع Bresenham) بترتيب الرسام
المعلن، وتقيس التداخل، وتثبت أن النمط الصارم
يرفض ما يتخطاه المتساهل. حقل رخصة الكود في
حزمة القلم (``licence`` قاموس) يُحمل هنا باسم
``semapix_licence`` لأن ``licence`` في نمط
الوردة هو عقد النقل نفسه؛ تصدير JSON بصيغة
حزمة القلم يعيد التسمية، ولا تتغير أي بصمة
إثبات.

الفرق عن القدرات القريبة (تحقّق من
capabilities.json: لا مكافئ مسجّل):
``film.claudepxl`` بكسل-كود بعمليات رسم مرتبة
على كانفس؛ و``film.gridforge`` تلتقط شبكة
أصلية من سبرايت مفرط العينة؛ و``film.pixvec``
تحوّل بكسلًا طبقيًا إلى متجه؛ و``film.cosprite``
و``film.sprite_manifest`` دفاتر وبيانات سبرايت؛
و``film.partpose`` تقص رسمة معتمدة إلى أجزاء؛
semapix مصدرها تيار JSONL دلالي: سجلات لوحات
وسبرايتات ومناطق مسماة ملءًا وخطًا تُرسّم
بترتيب معلن مع قياس تداخل وإثبات صارم/متساهل.

- :func:`semapix_parse` تحليل التيار إلى سجلات.
- :func:`semapix_render` ترسيم كل سبرايت.
- :func:`semapix_measure` قياسات التيار والرسم.
- :func:`semapix_source_text` المصدر القانوني.
- :func:`semapix_png_bytes` ورقة السبرايتات.
- :func:`semapix_outputs` المخرجات وبصماتها.
- :func:`semapix_compile` تجميع العقد وحكمه.
- :func:`semapix_manifest_text` بيان العقد.
- :func:`semapix_export_json_text` تصدير JSON.
- :func:`semapix_export_csv_text` تصدير CSV.
- :func:`semapix_demo_bundle` حزمة العرض الواقعية.
البوابة ``semapix_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, stem,
stream, probe_stream, ceilings, scale, renderer,
semapix_licence, account, telemetry, api_key,
remote_asset, measures, outputs, compile_hash,
rendered, status, accepted} بثماني ضمانات.
الإعفاءات بكود دقيق + سبب. الفحص مربوط بمصنع
``gate_check_fn`` المشترك، ومساعد البصمة مربوط
بالمشترك. تحذير واحد خاص بالوردة: سقف تداخل
معلن أكبر من ضعف التداخل المقاس يترك منطقة
تدفن أخرى دون أن يلاحظ أحد فتحذّر (القلم لا
تحذير عنده؛ موثّق، ولا يغيّر حقائق الإثبات
الجيدة/السيئة).

حد صريح: مضيف scbrown/pixelsrc (MIT كما دوّنها
القلم، عقد فقط) وعيناته ورسمه تبقى خارجًا؛
البوابة تحلّل وترسّم وتحكم هنا محليًا فقط، ولا
يُدّعى أن المضيف شُغّل.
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

CAPABILITY = "film.semapix"

SEMAPIX_GUARANTEES = (
    ("stream", "the source is a JSONL stream of typed "
     "records; every line parses, record types are known, "
     "and duplicate palette/sprite names block"),
    ("registry", "sprites resolve their palette from the "
     "palette registry and every region colour exists in "
     "it; an unknown palette or colour blocks"),
    ("regions", "art is named semantic regions, not a hex "
     "grid: fill regions are polygons of >=3 points, line "
     "regions are paths of >=2 points, all coordinates "
     "inside the sprite, and regions really rasterise"),
    ("paint", "regions paint in declared order; pixels "
     "painted more than once (overlap) are measured "
     "against a ceiling and opaque coverage against a "
     "floor, so a region cannot silently bury another"),
    ("strict", "strict mode rejects an unknown record "
     "type or field; lenient mode skips it and counts the "
     "skip — the same probe stream proves both"),
    ("licence", "contract MIT; no code, sample or asset "
     "bundled or copied"),
    ("local", "parsing, rasterising and checks run "
     "locally; no account, telemetry or hosted generator"),
    ("ship", "sheet and canonical source shipped verbatim "
     "and hashed; re-render is byte-identical"))
SEMAPIX_STATUSES = ("completed", "failed")
SEMAPIX_LOCAL = ("local", "mock", "living-pen",
                 "semapix-local", "browser-local")

_semapix_hash = _gate_hash
_PALETTE_FIELDS = {"type", "name", "colors"}
_SPRITE_FIELDS = {"type", "name", "palette", "size",
                  "regions"}


def semapix_parse(stream, strict=True):
    """تحليل تيار JSONL إلى (لوحات، سبرايتات،
    ميتا)؛ الصارم يرفض المجهول والمتساهل يتخطاه
    ويعدّه."""
    palettes, sprites, skipped, records = {}, {}, 0, 0
    for ln, line in enumerate(
            str(stream).splitlines(), 1):
        if not line.strip():
            continue
        try:
            rec = json.loads(line)
        except ValueError as exc:
            raise ValueError(
                "line %d does not parse: %s" % (ln, exc))
        if not isinstance(rec, dict):
            raise ValueError("line %d is not a record" % ln)
        records += 1
        kind = rec.get("type")
        if kind not in ("palette", "sprite"):
            if strict:
                raise ValueError(
                    "line %d unknown record type %r in "
                    "strict mode" % (ln, kind))
            skipped += 1
            continue
        allowed = (_PALETTE_FIELDS if kind == "palette"
                   else _SPRITE_FIELDS)
        extra = sorted(set(rec) - allowed)
        if extra:
            if strict:
                raise ValueError(
                    "line %d unknown field(s) %s in strict "
                    "mode" % (ln, extra))
            skipped += 1
            rec = {k: v for k, v in rec.items()
                   if k in allowed}
        name = rec.get("name")
        if not name:
            raise ValueError("line %d record has no name"
                             % ln)
        registry = palettes if kind == "palette" else sprites
        if name in registry:
            raise ValueError(
                "duplicate %s name %r" % (kind, name))
        registry[name] = rec
    if not palettes or not sprites:
        raise ValueError(
            "stream needs >=1 palette and >=1 sprite")
    return palettes, sprites, {"records": records,
                                "skipped": skipped}


def _in_polygon(px, py, poly):
    inside = False
    for i in range(len(poly)):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % len(poly)]
        if (y1 > py) != (y2 > py):
            if px < x1 + (py - y1) * (x2 - x1) / (y2 - y1):
                inside = not inside
    return inside


def _line_points(a, b):
    x0, y0 = a
    x1, y1 = b
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err, pts = dx + dy, []
    while True:
        pts.append((x0, y0))
        if (x0, y0) == (x1, y1):
            return pts
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def semapix_render(bundle):
    """ترسيم كل سبرايت بترتيب الرسام المعلن؛
    شبكات وإحصاءات رسم خام."""
    palettes, sprites, meta = semapix_parse(
        bundle.get("stream") or "", strict=True)
    grids, stats = {}, {
        "records": meta["records"], "regions": 0,
        "segments": 0, "filled": 0, "lined": 0,
        "overlap": 0, "opaque": 0, "colors_used": set()}
    for name in sorted(sprites):
        spr = sprites[name]
        pal = palettes.get(spr.get("palette"))
        if pal is None:
            raise ValueError(
                "sprite %r palette %r not in registry"
                % (name, spr.get("palette")))
        colors = pal.get("colors") or {}
        if len(colors) < 2:
            raise ValueError(
                "palette %r needs >=2 colours"
                % spr.get("palette"))
        w, h = (int(v) for v in spr.get("size") or (0, 0))
        if w < 2 or h < 2:
            raise ValueError("sprite %r size not declared"
                             % name)
        regions = spr.get("regions") or {}
        if not regions:
            raise ValueError("sprite %r has no regions"
                             % name)
        grid = [["."] * w for _ in range(h)]
        painted = [[0] * w for _ in range(h)]
        for rname, region in regions.items():
            sym = region.get("color")
            if sym not in colors:
                raise ValueError(
                    "region %r colour %r not in palette %r"
                    % (rname, sym, spr.get("palette")))
            stats["regions"] += 1
            stats["colors_used"].add(
                (spr.get("palette"), sym))
            fill, line = region.get("fill"), region.get("line")
            if bool(fill) == bool(line):
                raise ValueError(
                    "region %r needs exactly one of "
                    "fill/line" % rname)
            pts = fill or line
            if len(pts) < (3 if fill else 2):
                raise ValueError(
                    "region %r %s needs >=%d points"
                    % (rname, "fill" if fill else "line",
                       3 if fill else 2))
            for x, y in pts:
                if not (0 <= x < w and 0 <= y < h):
                    raise ValueError(
                        "region %r point (%s,%s) outside "
                        "%dx%d sprite" % (rname, x, y, w, h))
            if fill:
                cells = [(x, y) for y in range(h)
                         for x in range(w)
                         if _in_polygon(x + 0.5, y + 0.5,
                                        fill)]
                stats["filled"] += len(cells)
            else:
                cells = []
                for a, b in zip(line, line[1:]):
                    stats["segments"] += 1
                    cells.extend(_line_points(
                        tuple(a), tuple(b)))
                stats["lined"] += len(set(cells))
            for x, y in cells:
                if painted[y][x]:
                    stats["overlap"] += 1
                painted[y][x] += 1
                grid[y][x] = sym
        stats["opaque"] += sum(
            1 for row in grid for c in row if c != ".")
        grids[name] = ["".join(r) for r in grid]
    stats["palettes"] = len(palettes)
    stats["sprites"] = len(sprites)
    stats["colors_used"] = len(stats["colors_used"])
    return grids, stats, palettes, sprites


def semapix_measure(bundle):
    """قياسات التيار والترسيم ومجسّ الصارم/
    المتساهل، معادة من الرسم نفسه."""
    grids, st, _pal, _sprites = semapix_render(bundle)
    probe = bundle.get("probe_stream") or ""
    try:
        semapix_parse(probe, strict=True)
        strict_rejects = 0
    except ValueError:
        strict_rejects = 1
    _p, _s, meta = semapix_parse(probe, strict=False)
    scale = int(bundle.get("scale") or 0)
    return {
        "records": st["records"],
        "palettes": st["palettes"], "sprites": st["sprites"],
        "regions": st["regions"], "segments": st["segments"],
        "filled": st["filled"], "lined": st["lined"],
        "overlap": st["overlap"], "opaque": st["opaque"],
        "colors_used": st["colors_used"],
        "strict_rejects": strict_rejects,
        "lenient_skipped": meta["skipped"],
        "scale": scale,
        "render_w": sum(len(grids[n][0])
                        for n in sorted(grids)) * scale,
        "render_h": max(len(grids[n])
                        for n in sorted(grids)) * scale}


def semapix_source_text(bundle):
    """إعادة إصدار التيار قانونيًا (مفاتيح مرتبة؛
    ترتيب المناطق ترتيب رسام فلا يُعاد ترتيبه)."""
    lines = []
    for line in str(bundle.get("stream") or "").splitlines():
        if not line.strip():
            continue
        rec = json.loads(line)
        ordered = {}
        for key in sorted(rec):
            if key == "regions":
                ordered[key] = {
                    name: {k: region[k]
                           for k in sorted(region)}
                    for name, region in rec[key].items()}
            elif key == "colors":
                ordered[key] = {k: rec[key][k]
                                for k in sorted(rec[key])}
            else:
                ordered[key] = rec[key]
        lines.append(json.dumps(
            ordered, separators=(",", ":")))
    return "\n".join(lines) + "\n"


def semapix_png_bytes(bundle):
    """ورقة السبرايتات الحقيقية جنبًا إلى جنب
    بمقياس أقرب جار صحيح."""
    from PIL import Image
    grids, _st, palettes, sprites = semapix_render(bundle)
    names = sorted(grids)
    width = sum(len(grids[n][0]) for n in names)
    height = max(len(grids[n]) for n in names)
    img = Image.new("RGBA", (width, height))
    px = img.load()
    x_off = 0
    for name in names:
        colors = palettes[sprites[name]["palette"]]["colors"]
        for y, row in enumerate(grids[name]):
            for x, sym in enumerate(row):
                if sym == ".":
                    continue
                c = list(colors[sym])
                px[x_off + x, y] = tuple(
                    c + [255] * (4 - len(c)))
        x_off += len(grids[name][0])
    scale = int(bundle.get("scale") or 1)
    if scale > 1:
        img = img.resize((width * scale, height * scale),
                         Image.NEAREST)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def semapix_outputs(bundle):
    """ورقة + مصدر قانوني، بصمات معادة من
    البايتات والنص الحقيقيين."""
    stem = bundle.get("stem") or "project"
    return {
        "sheet": {"file": stem + "_sheet.png",
                  "hash": _semapix_hash(
                      semapix_png_bytes(bundle).hex())},
        "source": {"file": stem + "_source.jsonl",
                   "hash": _semapix_hash(
                       semapix_source_text(bundle))}}


def semapix_compile(title, bundle):
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    m = semapix_measure(bundle)
    body = {"title": title, "sprites": m["sprites"],
            "regions": m["regions"], "opaque": m["opaque"],
            "overlap": m["overlap"],
            "outputs": {k: v["file"] for k, v in
                        semapix_outputs(bundle).items()}}
    body["compile_hash"] = _semapix_hash(body)
    return body


def _semapix_compile_bundle(b):
    return semapix_compile(b.get("title"), b)


def semapix_manifest_text(bundle):
    compiled = _semapix_compile_bundle(bundle)
    outputs = semapix_outputs(bundle)
    lines = ["semapix %s" % compiled["title"],
             "sprites %d regions %d opaque %d overlap %d"
             % (compiled["sprites"], compiled["regions"],
                compiled["opaque"], compiled["overlap"]),
             "sheet %s %s" % (outputs["sheet"]["file"],
                              outputs["sheet"]["hash"]),
             "source %s %s" % (outputs["source"]["file"],
                               outputs["source"]["hash"]),
             "compile %s" % compiled["compile_hash"]]
    return "\n".join(lines) + "\n"


def semapix_export_json_text(bundle):
    return json.dumps(bundle, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def semapix_export_csv_text(bundle):
    m = semapix_measure(bundle)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["measure", "value"])
    for key in sorted(m):
        writer.writerow([key, m[key]])
    return buf.getvalue()


def _semapix_raw_findings(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message,
                         "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("semapix-invalid-input", "error",
            "semapix bundle must be a dict",
            "declare a semapix bundle", "local")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("semapix-board-undeclared", "error",
            "semapix name not declared",
            "declare board {name}", "local")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("semapix-licence", "error",
            "licence %r is not contract-only "
            "(scbrown/pixelsrc, MIT as Pen documented "
            "2026-12-13; semantic named-region pixel "
            "source; house pattern contract-only, host "
            "samples/art outside, no code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied",
            "licence")
    try:
        m = semapix_measure(d)
    except (ValueError, TypeError, IndexError,
            KeyError) as exc:
        msg = str(exc)
        if "registry" in msg or "palette" in msg:
            guarantee = "registry"
        elif "region" in msg or "outside" in msg \
                or "size not declared" in msg:
            guarantee = "regions"
        else:
            guarantee = "stream"
        add("semapix-" + guarantee, "error",
            "source does not compile: %s" % exc,
            "declare a stream the gate can rasterise",
            guarantee)
        return findings, isinstance(d.get("rendered"), dict), \
            False, {}
    declared = d.get("measures") or {}
    for key in ("records", "palettes", "sprites", "regions",
                "segments", "filled", "lined", "overlap",
                "opaque", "colors_used", "strict_rejects",
                "lenient_skipped", "scale", "render_w",
                "render_h"):
        if declared.get(key) != m[key]:
            add("semapix-stream", "error",
                "measures declare %s=%r, compiler "
                "measures %r" % (key, declared.get(key),
                                 m[key]),
                "ship the recomputed measures", "stream")
    ceilings = d.get("ceilings") or {}
    cap = ceilings.get("max_overlap")
    if cap is None or m["overlap"] > int(cap):
        add("semapix-paint", "error",
            "overlap %d pixels painted more than "
            "once, ceiling %r; a region buries another"
            % (m["overlap"], cap),
            "paint regions without burying each other",
            "paint")
    elif int(cap) > 2 * m["overlap"]:
        add("semapix-loose-overlap", "warning",
            "overlap ceiling %s is more than twice "
            "the measured overlap %d; a region could "
            "bury another unnoticed"
            % (cap, m["overlap"]),
            "declare a tight overlap ceiling or accept "
            "the buried pixels", "paint")
    floor = ceilings.get("min_opaque")
    if floor is None or m["opaque"] < int(floor):
        add("semapix-paint", "error",
            "opaque coverage %d, floor %r; the "
            "regions barely paint anything"
            % (m["opaque"], floor),
            "paint real opaque coverage", "paint")
    if not m["strict_rejects"]:
        add("semapix-strict", "error",
            "strict mode accepted the probe "
            "stream; unknown records must reject",
            "probe with an unknown record or field",
            "strict")
    if m["lenient_skipped"] < 1:
        add("semapix-strict", "error",
            "lenient mode skipped %d probe "
            "records; the skip must be counted"
            % m["lenient_skipped"],
            "count every lenient skip", "strict")
    if m["scale"] < 1 or d.get("scale") != m["scale"]:
        add("semapix-regions", "error",
            "scale %r; integer nearest scale "
            "only" % d.get("scale"),
            "scale by a whole number", "regions")
    try:
        if semapix_png_bytes(d) != semapix_png_bytes(d):
            add("semapix-ship", "error",
                "re-render differs; same source must "
                "give same pixels",
                "make the sheet render deterministic",
                "ship")
    except (ValueError, TypeError, IndexError,
            KeyError) as exc:
        add("semapix-ship", "error",
            "sheet does not re-render: %s" % exc,
            "render the sheet locally", "ship")
    semapix_licence = d.get("semapix_licence") or {}
    if semapix_licence.get("code") != "MIT":
        add("semapix-licence", "error",
            "semapix licence %r; contract is MIT"
            % (semapix_licence,),
            "declare the MIT contract", "licence")
    if semapix_licence.get("assets_bundled"):
        add("semapix-licence", "error",
            "code/sample assets bundled; the "
            "gate carries the contract, not the drawing",
            "bundle no code, sample or art",
            "licence")
    try:
        outputs = semapix_outputs(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("semapix-invalid-input", "error", str(exc),
            "declare a bundle outputs can hold", "ship")
        outputs = {}
    declared_out = d.get("outputs") or {}
    for kind in ("sheet", "source"):
        got = declared_out.get(kind) or {}
        want = outputs.get(kind) or {}
        if got.get("file") != want.get("file"):
            add("semapix-ship", "error",
                "%s output %r, gate writes %r"
                % (kind, got.get("file"), want.get("file")),
                "write sheet + canonical source", "ship")
        elif got.get("hash") != want.get("hash"):
            add("semapix-ship", "error",
                "%s hash does not recompute from the "
                "real bytes" % kind,
                "ship the recomputed output hashes", "ship")
    if d.get("renderer") not in SEMAPIX_LOCAL:
        add("semapix-local", "error",
            "renderer %r is not local" % d.get("renderer"),
            "parse and rasterise locally", "local")
    for key in ("account", "telemetry", "api_key",
                "remote_asset"):
        if d.get(key):
            add("semapix-local", "error",
                "%s %r declared; local means local"
                % (key, d.get(key)),
                "drop account, telemetry and remote assets",
                "local")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        compiled = _semapix_compile_bundle(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("semapix-invalid-input", "error", str(exc),
            "declare a bundle the compiler can hold", "ship")
        compiled = None
    if compiled is not None:
        facts = {"sprites": compiled["sprites"],
                 "regions": compiled["regions"],
                 "opaque": compiled["opaque"],
                 "overlap": compiled["overlap"],
                 "compile_hash": compiled["compile_hash"],
                 "semapix_ready": not any(
                     f["severity"] == "error"
                     for f in findings)}
        if d.get("compile_hash") is not None \
                and compiled["compile_hash"] \
                != d["compile_hash"]:
            add("semapix-ship", "error",
                "compile hash does not recompute",
                "ship the recomputed compile", "ship")
            facts["semapix_ready"] = False
        if complete:
            if rendered != compiled:
                add("semapix-rendered-mismatch", "error",
                    "rendered semapix compile differs "
                    "from semapix_compile output",
                    "ship semapix_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in SEMAPIX_STATUSES:
        add("semapix-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "ship")
    elif status == "failed":
        add("semapix-output-failed", "error",
            "semapix marked failed",
            "recompile the source; do not ship", "ship")
    return findings, complete, verified, facts


def _semapix_evaluate(d):
    raw, complete, verified, facts = \
        _semapix_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "semapix-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without "
                            "a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "semapix-accept-unknown-code",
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


def _semapix_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("semapix bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "stem",
            "stream", "probe_stream", "ceilings",
            "scale", "renderer", "semapix_licence",
            "account", "telemetry", "api_key",
            "remote_asset", "measures", "outputs",
            "compile_hash")}
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def semapix_plan(d):
    """تخطّط بوابة semapix: board/licence/title/
    stem/stream/probe_stream/ceilings/scale/
    renderer/semapix_licence + rendered/status/
    accepted. الجاهزية تحتاج صفر أخطاء واكتمالًا
    وتحققًا."""
    return _gate_plan("semapix", _semapix_normalise,
                      _semapix_evaluate, d)


semapix_check = _gate_check_fn(
    "semapix", "a", _semapix_evaluate,
    "semapix_coverage",
    doc="تتحقق من قاموس :func:`semapix_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


semapix_report = _gate_report_fn(
    "semapix", semapix_check,
    doc="نتيجة البوابة + عدّات لكل كود.")


def semapix_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة
    semapix الخاصة (الكود ثم الشدة بين قوسين)."""
    result = semapix_check(plan)
    lines = ["semapix: %d error(s), %d warning(s), "
             "semapix_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["semapix_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"],
                                     f["severity"],
                                     f["message"]))
    return "\n".join(lines)


def semapix_coverage():
    """ضمانات semapix الثماني، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تعيد الحساب
    بنفسها (المصدر تيار JSONL بسجلات مكتوبة وكل
    سطر يحلّل وأنواع السجلات معروفة وأسماء
    اللوحات/السبرايتات المكررة تحظر، السبرايتات
    تحل لوحتها من سجل اللوحات وكل لون منطقة موجود
    فيه ولوحة أو لون مجهول يحظر، الفن مناطق دلالية
    مسماة لا شبكة hex ومناطق الملء مضلعات بثلاث
    نقاط على الأقل والخط مسارات بنقطتين على الأقل
    وكل الإحداثيات داخل السبرايت والمناطق تُرسّم
    فعلًا، المناطق ترسم بترتيب معلن والبكسلات
    المرسومة أكثر من مرة تقاس ضد سقف والتغطية
    المعتمة ضد أرضية فلا منطقة تدفن أخرى صامتة،
    النمط الصارم يرفض نوع سجل أو حقلًا مجهولًا
    والمتساهل يتخطاه ويعد التخطي والتيار المجسّ
    نفسه يثبت الاثنين، عقد MIT ولا كود ولا عينة
    ولا أصل مدمج أو منسوخ، تحليل وترسيم وفحوص
    محليًا وبلا حساب ولا قياس ولا مولّد مستضاف)؛
    عينات المضيف ورسمه (scbrown/pixelsrc، MIT
    كما دوّنها القلم، عقد فقط) تبقى خارجًا."""
    return _gate_coverage(SEMAPIX_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in SEMAPIX_GUARANTEES])


def _handler(payload):
    """حكم film.semapix على حزمة معلنة.

    بحمولة فيها title وstream بلا rendered
    يُجمَّع العقد هنا أولًا (mode: "measure")؛
    بلا مخرج تُحكم الحزمة كما هي (mode:
    "declared")؛ حزمة داخل مفتاح bundle تُفك
    أولًا."""
    if not isinstance(payload, dict):
        raise ValueError("semapix needs a dict payload")
    bundle = dict(payload.get("bundle") or payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("stream") is None:
            raise ValueError(
                "semapix needs rendered, or title+stream")
        bundle["rendered"] = _semapix_compile_bundle(bundle)
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = semapix_report(semapix_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة مصدر بكسل بمناطق دلالية مسماة: المصدر تيار JSONL بسجلات مكتوبة وكل سطر يحلّل وأنواع السجلات معروفة وأسماء اللوحات والسبرايتات المكررة تحظر، والسبرايتات تحل لوحتها من سجل اللوحات وكل لون منطقة موجود فيه ولوحة أو لون مجهول يحظر، والفن مناطق دلالية مسماة لا شبكة hex ومناطق الملء مضلعات بثلاث نقاط على الأقل والخط مسارات بنقطتين على الأقل وكل الإحداثيات داخل السبرايت والمناطق تُرسّم فعلًا ملءًا باحتواء مركز البكسل وخطًا بقطع Bresenham، والمناطق ترسم بترتيب الرسام المعلن والبكسلات المرسومة أكثر من مرة تقاس ضد سقف والتغطية المعتمة ضد أرضية فلا منطقة تدفن أخرى صامتة، والنمط الصارم يرفض نوع سجل أو حقلًا مجهولًا والمتساهل يتخطاه ويعد التخطي والتيار المجسّ نفسه يثبت الاثنين، وعقد MIT ولا كود ولا عينة ولا أصل مدمج أو منسوخ، وتحليل وترسيم وفحوص محليًا وبلا حساب ولا قياس عن بُعد ولا مولّد مستضاف، والورقة والمصدر القانوني يُشحنان حرفيًا مبصومين وإعادة التصيير مطابقة بايتًا وورقة سبرايتات PNG وبيان وتصدير JSON وCSV قبل الشحن (semapix stream registry regions paint strict jsonl palette sprite polygon overlap lenient)',
        'board{name}, licence, title, stem, stream, probe_stream, ceilings, scale, renderer, semapix_licence, account, telemetry, api_key, remote_asset, measures, outputs, compile_hash, rendered? | title+stream, accepted?'),
}


def semapix_demo_bundle():
    # فانوس وقمر هلالي كمناطق مسماة: ملء زجاج
    # ولهب، وخط محيط مغلق، وملء غطاء وقاعدة؛
    # القمر قرص ثماني مع نجمة معين.
    records = [
        {"type": "palette", "name": "night-pal",
         "colors": {"K": [36, 30, 26, 255],
                    "W": [246, 238, 220, 255],
                    "R": [154, 44, 58, 255],
                    "Y": [255, 214, 96, 255],
                    "O": [232, 126, 44, 255],
                    "B": [52, 96, 140, 255]}},
        {"type": "sprite", "name": "lantern",
         "palette": "night-pal", "size": [12, 14],
         "regions": {
             "glass": {"color": "W",
                       "fill": [[3, 3], [8, 3], [8, 10],
                                [3, 10]]},
             "flame": {"color": "O",
                       "fill": [[5, 5], [6, 5], [7, 8],
                                [4, 8]]},
             "core": {"color": "Y",
                      "fill": [[5, 6], [6, 6], [6, 8],
                               [5, 8]]},
             "cap": {"color": "R",
                     "fill": [[4, 1], [7, 1], [8, 3],
                              [3, 3]]},
             "base": {"color": "B",
                      "fill": [[2, 10], [9, 10], [10, 12],
                               [1, 12]]},
             "outline": {"color": "K",
                         "line": [[3, 3], [8, 3], [8, 10],
                                  [3, 10], [3, 3]]}}},
        {"type": "sprite", "name": "moon",
         "palette": "night-pal", "size": [10, 10],
         "regions": {
             "disc": {"color": "Y",
                      "fill": [[3, 1], [6, 1], [8, 3],
                               [8, 6], [6, 8], [3, 8],
                               [1, 6], [1, 3]]},
             "shadow": {"color": "B",
                        "fill": [[5, 1], [8, 3], [8, 6],
                                 [5, 8], [7, 5]]},
             "star": {"color": "W",
                      "fill": [[8, 0], [9, 1], [8, 2],
                               [7, 1]]}}}]
    stream = "\n".join(json.dumps(r) for r in records) + "\n"
    probe = "\n".join(json.dumps(r) for r in records + [
        {"type": "note", "name": "scribble",
         "text": "make it glow"}]) + "\n"
    bundle = {
        "board": {"name": "semapix-lantern-demo"},
        "licence": "contract-only",
        "title": "semapix-lantern-demo",
        "stem": "semapix/lantern",
        "stream": stream, "probe_stream": probe,
        "ceilings": {"max_overlap": 48, "min_opaque": 100},
        "scale": 8,
        "renderer": "semapix-local",
        "semapix_licence": {"code": "MIT",
                            "assets_bundled": False},
        "account": None, "telemetry": None,
        "api_key": None, "remote_asset": None}
    bundle["measures"] = semapix_measure(bundle)
    bundle["outputs"] = semapix_outputs(bundle)
    compiled = _semapix_compile_bundle(bundle)
    bundle["compile_hash"] = compiled["compile_hash"]
    bundle["rendered"] = compiled
    return bundle
