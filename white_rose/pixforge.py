"""
بوابة سبرايتات من وصفات قابلة لإعادة الإنتاج
(film.pixforge).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``pixforge`` في القلم الحي: أفكار سير عمل
مدروسة 2026-12-12 من Tolgrim-arch/PixelAI-Tools
(MIT كما دوّنها القلم من قائمة الويب — أدوات بايثون
حتمية تصنع سبرايتات وأوراق سبرايت وأصولًا
أيزومترية/فوكسل ومؤثرات إجرائية وتحريكًا من أوامر
ووصفات JSON قابلة لإعادة الإنتاج، مع فحوص فرق
بكسل ولوحة ودرز بلاط وبيان أوامر مقروء آليًا
للوكلاء؛ الأدوات ووصفاتها وأصولها تبقى خارجًا،
عقد فقط). لا كود ولا نص ولا وصفة ولا أصل منسوخ
عدا بيانات الإثبات الاصطناعية نفسها التي هي
العقد. البوابة تصيّر فعلًا شبكة الوصفة بمقياس
صحيح أقرب جار، وتولّد كل إطار مؤثرات رياضيًا،
وتقيس استعمال اللوحة والبكسلات المعزولة ودرزات
البلاط وفروق البكسل بين الإطارات المتتالية،
وتعيد التصيير لتثبت أن الوصفة نفسها تعطي
البايتات نفسها. حقل رخصة الكود في حزمة القلم
(``licence`` قاموس) يُحمل هنا باسم
``pixforge_licence`` لأن ``licence`` في نمط
الوردة هو عقد النقل نفسه؛ تصدير JSON بصيغة حزمة
القلم يعيد التسمية، ولا تتغير أي بصمة إثبات.
قياسات الحزمة المعلنة هي مفاتيح القلم الاثنا عشر
(بلا ``scale``؛ المقياس داخل الوصفة نفسها)،
بينما قياس البوابة الكامل وCSV يحملانه.

الفرق عن القدرات القريبة (تحقّق من
capabilities.json: لا مكافئ مسجّل):
``film.cosprite`` و``film.sprite_manifest``
دفاتر وبيانات سبرايت، و``film.atlaspack`` وصفة
إلى حزمة أطلس موثّقة، و``film.gridpix`` مواصفة
شبكة إلى أصل بكسل؛ pixforge وصفة JSON واحدة
(لوحة + شبكة) مع مؤثرات إجرائية مولّدة وبلاط
سلس الدرز وبيان أوامر مقروء آليًا في عقد واحد.

- :func:`pixforge_sprite_pixels` بكسلات السبرايت.
- :func:`pixforge_vfx_frames` إطارات المؤثرات.
- :func:`pixforge_measure` قياسات الوصفة والمؤثرات.
- :func:`pixforge_png_bytes` سبرايت PNG الحقيقي.
- :func:`pixforge_vfx_png_bytes` ورقة مؤثرات PNG.
- :func:`pixforge_recipe_hash` بصمة الوصفة القانونية.
- :func:`pixforge_outputs` المخرجات وبصماتها.
- :func:`pixforge_compile` تجميع العقد وحكمه.
- :func:`pixforge_manifest_text` بيان العقد.
- :func:`pixforge_export_json_text` تصدير JSON.
- :func:`pixforge_export_csv_text` تصدير CSV.
- :func:`pixforge_demo_bundle` حزمة العرض الواقعية.
البوابة ``pixforge_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, stem,
recipe, vfx, tile, commands, renderer,
pixforge_licence, account, telemetry, api_key,
remote_asset, measures, recipe_hash, outputs,
compile_hash, rendered, status, accepted} بتسع
ضمانات. الإعفاءات بكود دقيق + سبب. الفحص مربوط
بمصنع ``gate_check_fn`` المشترك، ومساعد البصمة
مربوط بالمشترك. تحذير واحد خاص بالوردة: سقف
ألوان معلن أكبر من الألوان المستعملة فعلًا يترك
ميزانية لوحة بلا حاجة فيحذّر (القلم لا تحذير
عنده؛ موثّق، ولا يغيّر حقائق الإثبات
الجيدة/السيئة؛ سقف البكسلات المعزولة تسامح
ضجيج لا ميزانية، فلا تحذير عليه).

حد صريح: مضيف Tolgrim-arch/PixelAI-Tools (MIT
كما دوّنها القلم، عقد فقط) وأدواته ووصفاته
وأصوله تبقى خارجًا؛ البوابة تصيّر وتولّد وتحكم
هنا محليًا فقط، ولا يُدّعى أن المضيف شُغّل.
"""
import csv
import io
import json
import math

from .gate_report import gate_plan as _gate_plan
from .gate_report import \
    gate_check_fn as _gate_check_fn
from .gate_report import gate_report_fn as _gate_report_fn
from .gate_report import \
    gate_coverage as _gate_coverage
from .gate_report import gate_hash as _gate_hash

CAPABILITY = "film.pixforge"

PIXFORGE_GUARANTEES = (
    ("recipe", "the sprite is a JSON recipe: palette + grid; "
     "every grid symbol resolves in the palette, rows are "
     "rectangular, scale is a positive integer (nearest)"),
    ("vfx", "procedural VFX frames are generated, not painted: "
     "sparkle/ring/burst from declared frames, size and "
     "colours; consecutive frames really differ"),
    ("inspect", "palette quality is measured: used colours "
     "within the declared cap, no unused palette entries, "
     "isolated single pixels counted against a ceiling"),
    ("tile", "a seamless tile really wraps: left/right and "
     "top/bottom edge pixel differences are measured"),
    ("commands", "the command manifest is machine-readable "
     "and exact: declared commands match the gate's own "
     "command table, each with args and outputs"),
    ("deterministic", "same recipe, same pixels: sprite and "
     "VFX sheet re-render byte-identical, recipe hash "
     "recomputes from canonical JSON"),
    ("licence", "contract MIT; no code, recipe or asset "
     "bundled or copied"),
    ("local", "rendering and checks run locally; no account, "
     "telemetry or hosted generator"),
    ("ship", "sprite and VFX sheet shipped verbatim and "
     "hashed; compile shipped verbatim and hashed, hashes "
     "recompute from the real bytes"))
PIXFORGE_STATUSES = ("completed", "failed")
PIXFORGE_LOCAL = ("local", "mock", "living-pen",
                  "pixforge-local", "browser-local")
PIXFORGE_VFX = ("sparkle", "ring", "burst")
PIXFORGE_COMMANDS = (
    {"name": "render", "args": ["recipe", "scale"],
     "outputs": ["sprite_png"]},
    {"name": "vfx", "args": ["kind", "frames", "size"],
     "outputs": ["vfx_sheet_png"]},
    {"name": "inspect", "args": ["recipe"],
     "outputs": ["palette_report"]},
    {"name": "tilecheck", "args": ["tile"],
     "outputs": ["seam_report"]},
    {"name": "commands", "args": ["json"],
     "outputs": ["command_manifest"]})
# مفاتيح القياسات المعلنة في الحزمة (عقد القلم:
# المقياس داخل الوصفة، لا في القياسات).
PIXFORGE_MEASURE_KEYS = (
    "sprite_w", "sprite_h", "render_w", "render_h",
    "palette_used", "palette_unused", "isolated",
    "vfx_frames", "vfx_min_diff", "tile_seam_x",
    "tile_seam_y", "commands")

_pixforge_hash = _gate_hash


def _rgba(value, what):
    if (not isinstance(value, (list, tuple))
            or len(value) not in (3, 4)
            or any(isinstance(c, bool)
                   or not isinstance(c, int)
                   or c < 0 or c > 255 for c in value)):
        raise ValueError("%s %r; RGB/RGBA ints 0-255 only"
                         % (what, value))
    return tuple(value) + (255,) * (4 - len(value))


def _grid(recipe, what):
    """صفوف شبكة مستطيلة كل رموزها في اللوحة."""
    if not isinstance(recipe, dict):
        raise ValueError("%s recipe must be a dict" % what)
    rows = recipe.get("grid") or []
    if not rows or not all(isinstance(r, str) and r
                           for r in rows):
        raise ValueError("%s grid missing" % what)
    width = len(rows[0])
    if width < 2 or any(len(r) != width for r in rows):
        raise ValueError("%s grid not rectangular" % what)
    palette = recipe.get("palette") or {}
    if not isinstance(palette, dict) or not palette:
        raise ValueError("%s palette missing" % what)
    for symbol, colour in palette.items():
        _rgba(colour, "%s palette %r" % (what, symbol))
    for row in rows:
        for symbol in row:
            if symbol not in palette:
                raise ValueError(
                    "%s symbol %r not in palette"
                    % (what, symbol))
    return rows, palette


def _scale(value, what):
    if isinstance(value, bool) or not isinstance(value, int) \
            or value < 1:
        raise ValueError("%s scale %r; positive integer "
                         "(nearest) only" % (what, value))
    return value


def pixforge_sprite_pixels(bundle):
    """بكسلات السبرايت عند مقياسه الأصلي من الوصفة."""
    rows, palette = _grid(bundle.get("recipe") or {}, "sprite")
    return [[_rgba(palette[symbol], "sprite")
             for symbol in row] for row in rows]


def pixforge_vfx_frames(bundle):
    """كل إطار مؤثرات شبكة بكسلات، من الرياضيات وحدها:
    وميض معيّن نابض، أو حلقة متسعة، أو انفجار
    بثمانية أشعة تنمو وتخفت، حول مركز الإطار."""
    vfx = bundle.get("vfx") or {}
    kind = vfx.get("kind")
    if kind not in PIXFORGE_VFX:
        raise ValueError("vfx kind %r; one of %r"
                         % (kind, PIXFORGE_VFX))
    count = vfx.get("frames")
    size = vfx.get("size")
    if isinstance(count, bool) or not isinstance(count, int) \
            or isinstance(size, bool) \
            or not isinstance(size, int) \
            or count < 2 or size < 8:
        raise ValueError("vfx frames %r size %r; ints, "
                         "frames >= 2, size >= 8"
                         % (count, size))
    core = _rgba(vfx.get("core") or (255, 240, 190, 255),
                 "vfx core")
    edge = _rgba(vfx.get("edge") or (230, 140, 40, 255),
                 "vfx edge")
    clear = (0, 0, 0, 0)
    centre = (size - 1) / 2.0
    frames = []
    for index in range(count):
        phase = index / float(count)
        pulse = 0.55 + 0.45 * math.sin(2 * math.pi * phase)
        frame = []
        for y in range(size):
            row = []
            for x in range(size):
                dx, dy = x - centre, y - centre
                radius = math.hypot(dx, dy)
                if kind == "sparkle":
                    reach = (abs(dx) + abs(dy)) \
                        / (centre * pulse)
                    pixel = core if reach < 0.35 else \
                        edge if reach < 1.0 else clear
                elif kind == "ring":
                    ring_r = centre * (0.2 + 0.75 * phase)
                    gap = abs(radius - ring_r)
                    pixel = core if gap < 1.0 else \
                        edge if gap < 2.0 else clear
                else:
                    ray = abs(math.sin(
                        4 * math.atan2(dy, dx)))
                    reach = centre * pulse
                    pixel = core if radius < reach * 0.4 else \
                        edge if radius < reach \
                        and ray < 0.25 else clear
                row.append(pixel)
            frame.append(row)
        frames.append(frame)
    return frames


def _frame_diff(first, second):
    return sum(1 for row_a, row_b in zip(first, second)
               for px_a, px_b in zip(row_a, row_b)
               if px_a != px_b)


def pixforge_measure(bundle):
    """قياسات معادة من الوصفة والمؤثرات والبلاط
    المرسومة فعلًا: أبعاد ومقياس وألوان مستعملة
    وميتة وبكسلات معزولة وفروق إطارات ودرزا بلاط
    وعدد أوامر."""
    recipe = bundle.get("recipe") or {}
    rows, palette = _grid(recipe, "sprite")
    tile_rows, tile_palette = _grid(bundle.get("tile") or {},
                                    "tile")
    scale = _scale(recipe.get("scale"), "sprite")
    used = {symbol for row in rows for symbol in row}
    isolated = 0
    for y, row in enumerate(rows):
        for x, symbol in enumerate(row):
            if _rgba(palette[symbol], "sprite")[3] == 0:
                continue
            neighbours = [
                rows[ny][nx]
                for ny in (y - 1, y, y + 1)
                if 0 <= ny < len(rows)
                for nx in (x - 1, x, x + 1)
                if 0 <= nx < len(row)
                and (nx, ny) != (x, y)]
            if neighbours and all(n != symbol
                                  for n in neighbours):
                isolated += 1
    frames = pixforge_vfx_frames(bundle)
    diffs = [_frame_diff(frames[i], frames[i + 1])
             for i in range(len(frames) - 1)]
    tile_h, tile_w = len(tile_rows), len(tile_rows[0])
    seam_x = sum(
        abs(_rgba(tile_palette[tile_rows[y][0]], "tile")[k]
            - _rgba(tile_palette[tile_rows[y][tile_w - 1]],
                    "tile")[k])
        for y in range(tile_h) for k in range(3))
    seam_y = sum(
        abs(_rgba(tile_palette[tile_rows[0][x]], "tile")[k]
            - _rgba(tile_palette[tile_rows[tile_h - 1][x]],
                    "tile")[k])
        for x in range(tile_w) for k in range(3))
    return {
        "sprite_w": len(rows[0]), "sprite_h": len(rows),
        "scale": scale,
        "render_w": len(rows[0]) * scale,
        "render_h": len(rows) * scale,
        "palette_used": len(used),
        "palette_unused": len(set(palette) - used),
        "isolated": isolated,
        "vfx_frames": len(frames),
        "vfx_min_diff": min(diffs) if diffs else 0,
        "tile_seam_x": seam_x, "tile_seam_y": seam_y,
        "commands": len(PIXFORGE_COMMANDS)}


def _png(pixels, scale=1):
    from PIL import Image
    height, width = len(pixels), len(pixels[0])
    img = Image.new("RGBA", (width, height))
    img.putdata([px for row in pixels for px in row])
    if scale > 1:
        img = img.resize((width * scale, height * scale),
                         Image.NEAREST)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def pixforge_png_bytes(bundle):
    """سبرايت PNG الحقيقي بمقياس الوصفة الصحيح."""
    scale = _scale((bundle.get("recipe") or {}).get("scale"),
                   "sprite")
    return _png(pixforge_sprite_pixels(bundle), scale)


def pixforge_vfx_png_bytes(bundle):
    """ورقة مؤثرات PNG: الإطارات جنبًا إلى جنب
    بمقياسها المعلن."""
    frames = pixforge_vfx_frames(bundle)
    sheet = [[px for frame in frames for px in frame[y]]
             for y in range(len(frames[0]))]
    scale = _scale((bundle.get("vfx") or {}).get("scale", 1),
                   "vfx")
    return _png(sheet, scale)


def pixforge_recipe_hash(bundle):
    """بصمة الوصفة والمؤثرات والبلاط من JSON القانوني."""
    recipe = {key: (bundle.get(key) or {})
              for key in ("recipe", "vfx", "tile")}
    return _pixforge_hash(json.dumps(recipe, sort_keys=True))


def pixforge_outputs(bundle):
    """سبرايت وورقة مؤثرات، بصمات معادة من البايتات
    الحقيقية."""
    stem = bundle.get("stem") or "project"
    return {
        "sprite": {"file": stem + "_sprite.png",
                   "hash": _pixforge_hash(
                       pixforge_png_bytes(bundle).hex())},
        "vfx": {"file": stem + "_vfx.png",
                "hash": _pixforge_hash(
                    pixforge_vfx_png_bytes(bundle).hex())}}


def pixforge_compile(title, bundle):
    """تجميع العقد: أبعاد وألوان وإطارات وبصمة وصفة."""
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    m = pixforge_measure(bundle)
    body = {"title": title,
            "sprite": [m["sprite_w"], m["sprite_h"]],
            "render": [m["render_w"], m["render_h"]],
            "palette_used": m["palette_used"],
            "vfx_frames": m["vfx_frames"],
            "recipe_hash": pixforge_recipe_hash(bundle),
            "outputs": {k: v["file"] for k, v in
                        pixforge_outputs(bundle).items()}}
    body["compile_hash"] = _pixforge_hash(body)
    return body


def _pixforge_compile_bundle(b):
    return pixforge_compile(b.get("title"), b)


def pixforge_manifest_text(bundle):
    """بيان العقد: أبعاد وألوان وإطارات وبصمة وصفة
    ومخرجات."""
    compiled = _pixforge_compile_bundle(bundle)
    outputs = pixforge_outputs(bundle)
    lines = ["pixforge %s" % compiled["title"],
             "sprite %dx%d render %dx%d colours %d "
             "vfx_frames %d"
             % (compiled["sprite"][0], compiled["sprite"][1],
                compiled["render"][0], compiled["render"][1],
                compiled["palette_used"],
                compiled["vfx_frames"]),
             "recipe %s" % compiled["recipe_hash"]]
    for kind in ("sprite", "vfx"):
        lines.append("%s %s %s" % (kind,
                                   outputs[kind]["file"],
                                   outputs[kind]["hash"]))
    lines.append("compile %s" % compiled["compile_hash"])
    return "\n".join(lines) + "\n"


def pixforge_export_json_text(bundle):
    """تصدير JSON للحزمة كما أُعطيت."""
    return json.dumps(bundle, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def pixforge_export_csv_text(bundle):
    """تصدير CSV للقياسات المعادة."""
    m = pixforge_measure(bundle)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["measure", "value"])
    for key in sorted(m):
        writer.writerow([key, m[key]])
    return buf.getvalue()


def _limit(value):
    if isinstance(value, bool) or not isinstance(value, int):
        return None
    return value


def _pixforge_raw_findings(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message,
                         "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("pixforge-invalid-input", "error",
            "pixforge bundle must be a dict",
            "declare a pixforge bundle", "local")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("pixforge-board-undeclared", "error",
            "pixforge name not declared",
            "declare board {name}", "local")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("pixforge-licence", "error",
            "licence %r is not contract-only "
            "(Tolgrim-arch/PixelAI-Tools, MIT as Pen "
            "documented 2026-12-12; sprites from "
            "reproducible recipes; house pattern "
            "contract-only, host tools/recipes/assets "
            "outside, no code, recipe or asset copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied",
            "licence")
    try:
        m = pixforge_measure(d)
    except (ValueError, TypeError, IndexError,
            KeyError) as exc:
        add("pixforge-recipe", "error",
            "recipe does not render: %s" % exc,
            "declare a recipe the forge can render",
            "recipe")
        return findings, isinstance(d.get("rendered"), dict), \
            False, {}
    declared = d.get("measures") or {}
    for key in PIXFORGE_MEASURE_KEYS:
        if declared.get(key) != m[key]:
            add("pixforge-inspect", "error",
                "measures declare %s=%r, forge measures %r"
                % (key, declared.get(key), m[key]),
                "ship the recomputed measures", "inspect")
    if "scale" in declared and declared.get("scale") \
            != m["scale"]:
        add("pixforge-recipe", "error",
            "measures declare scale=%r, recipe scale %r; "
            "integer nearest scale only"
            % (declared.get("scale"), m["scale"]),
            "declare the recipe's integer scale", "recipe")
    recipe = d.get("recipe") or {}
    cap = _limit(recipe.get("max_colours"))
    if cap is None or cap < 1 or m["palette_used"] > cap:
        add("pixforge-inspect", "error",
            "%d colours used, cap %r"
            % (m["palette_used"], recipe.get("max_colours")),
            "keep used colours within the declared cap",
            "inspect")
    elif cap > m["palette_used"]:
        add("pixforge-loose-colours", "warning",
            "colour cap %d leaves palette budget the "
            "sprite does not use (%d colours measured); "
            "a tight cap keeps the palette honest"
            % (cap, m["palette_used"]),
            "declare the measured colour count as the "
            "cap or accept the slack", "inspect")
    if m["palette_unused"]:
        add("pixforge-inspect", "error",
            "%d palette entries never used; the recipe "
            "carries dead colours" % m["palette_unused"],
            "drop dead palette entries", "inspect")
    ceiling = _limit(recipe.get("max_isolated"))
    if ceiling is None or ceiling < 0 \
            or m["isolated"] > ceiling:
        add("pixforge-inspect", "error",
            "%d isolated pixels, ceiling %r; stray "
            "pixels read as noise"
            % (m["isolated"], recipe.get("max_isolated")),
            "join or remove stray pixels", "inspect")
    if m["vfx_min_diff"] < 1:
        add("pixforge-vfx", "error",
            "consecutive VFX frames identical; the "
            "effect does not move",
            "generate frames that really differ", "vfx")
    if m["tile_seam_x"] or m["tile_seam_y"]:
        add("pixforge-tile", "error",
            "tile seams measure x=%d y=%d; a seamless "
            "tile wraps with zero edge difference"
            % (m["tile_seam_x"], m["tile_seam_y"]),
            "wrap the tile with zero edge difference",
            "tile")
    if d.get("commands") != [dict(c) for c in
                             PIXFORGE_COMMANDS]:
        add("pixforge-commands", "error",
            "declared command manifest does not match "
            "the gate's command table",
            "declare the exact command table, each "
            "command with args and outputs", "commands")
    try:
        if pixforge_png_bytes(d) != pixforge_png_bytes(d) \
                or pixforge_vfx_png_bytes(d) \
                != pixforge_vfx_png_bytes(d):
            add("pixforge-deterministic", "error",
                "re-render differs; same recipe must "
                "give same pixels",
                "make rendering deterministic",
                "deterministic")
    except (ValueError, TypeError, IndexError,
            KeyError) as exc:
        add("pixforge-deterministic", "error",
            "recipe does not re-render: %s" % exc,
            "render sprite and VFX sheet locally",
            "deterministic")
    if d.get("recipe_hash") != pixforge_recipe_hash(d):
        add("pixforge-deterministic", "error",
            "recipe hash does not recompute from "
            "canonical JSON",
            "ship the recomputed recipe hash",
            "deterministic")
    pixforge_licence = d.get("pixforge_licence") or {}
    if pixforge_licence.get("code") != "MIT":
        add("pixforge-licence", "error",
            "pixforge licence %r; contract is MIT"
            % (pixforge_licence,),
            "declare the MIT contract", "licence")
    if pixforge_licence.get("assets_bundled"):
        add("pixforge-licence", "error",
            "code/recipe assets bundled; the gate "
            "carries the contract, not the drawing",
            "bundle no code, recipe or asset", "licence")
    try:
        outputs = pixforge_outputs(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("pixforge-invalid-input", "error", str(exc),
            "declare a bundle outputs can hold", "ship")
        outputs = {}
    declared_out = d.get("outputs") or {}
    for kind in ("sprite", "vfx"):
        got = declared_out.get(kind) or {}
        want = outputs.get(kind) or {}
        if got.get("file") != want.get("file"):
            add("pixforge-ship", "error",
                "%s output %r, gate writes %r"
                % (kind, got.get("file"), want.get("file")),
                "write sprite and VFX sheet", "ship")
        elif got.get("hash") != want.get("hash"):
            add("pixforge-ship", "error",
                "%s hash does not recompute from the "
                "real bytes" % kind,
                "ship the recomputed output hashes", "ship")
    if d.get("renderer") not in PIXFORGE_LOCAL:
        add("pixforge-local", "error",
            "renderer %r is not local" % d.get("renderer"),
            "render and check locally", "local")
    for key in ("account", "telemetry", "api_key",
                "remote_asset"):
        if d.get(key):
            add("pixforge-local", "error",
                "%s %r declared; local means local"
                % (key, d.get(key)),
                "drop account, telemetry and remote assets",
                "local")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        compiled = _pixforge_compile_bundle(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("pixforge-invalid-input", "error", str(exc),
            "declare a bundle the compiler can hold", "ship")
        compiled = None
    if compiled is not None:
        facts = {"sprite": compiled["sprite"],
                 "render": compiled["render"],
                 "palette_used": compiled["palette_used"],
                 "vfx_frames": compiled["vfx_frames"],
                 "recipe_hash": compiled["recipe_hash"],
                 "compile_hash": compiled["compile_hash"],
                 "pixforge_ready": not any(
                     f["severity"] == "error"
                     for f in findings)}
        if d.get("compile_hash") is not None \
                and compiled["compile_hash"] \
                != d["compile_hash"]:
            add("pixforge-ship", "error",
                "compile hash does not recompute",
                "ship the recomputed compile", "ship")
            facts["pixforge_ready"] = False
        if complete:
            if rendered != compiled:
                add("pixforge-rendered-mismatch", "error",
                    "rendered pixforge compile differs "
                    "from pixforge_compile output",
                    "ship pixforge_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in PIXFORGE_STATUSES:
        add("pixforge-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "ship")
    elif status == "failed":
        add("pixforge-output-failed", "error",
            "pixforge marked failed",
            "reforge the sprite; do not ship", "ship")
    return findings, complete, verified, facts


def _pixforge_evaluate(d):
    raw, complete, verified, facts = \
        _pixforge_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "pixforge-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without "
                            "a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "pixforge-accept-unknown-code",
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


def _pixforge_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("pixforge bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "stem", "recipe",
            "vfx", "tile", "commands", "renderer",
            "pixforge_licence", "account", "telemetry",
            "api_key", "remote_asset", "measures",
            "recipe_hash", "outputs", "compile_hash")}
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def pixforge_plan(d):
    """تخطّط بوابة pixforge: board/licence/title/stem/
    recipe/vfx/tile/commands/renderer/
    pixforge_licence + rendered/status/accepted.
    الجاهزية تحتاج صفر أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("pixforge", _pixforge_normalise,
                      _pixforge_evaluate, d)


pixforge_check = _gate_check_fn(
    "pixforge", "a", _pixforge_evaluate,
    "pixforge_coverage",
    doc="تتحقق من قاموس :func:`pixforge_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


pixforge_report = _gate_report_fn(
    "pixforge", pixforge_check,
    doc="نتيجة البوابة + عدّات لكل كود.")


def pixforge_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة
    pixforge الخاصة (الكود ثم الشدة بين قوسين)."""
    result = pixforge_check(plan)
    lines = ["pixforge: %d error(s), %d warning(s), "
             "pixforge_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["pixforge_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"],
                                     f["severity"],
                                     f["message"]))
    return "\n".join(lines)


def pixforge_coverage():
    """ضمانات pixforge التسع، كلها مفروضة، مع تغطية
    خط صادقة: الوردة البيضاء تعيد الحساب بنفسها
    (السبرايت وصفة JSON لوحة وشبكة وكل رمز شبكة
    يُحلّ في اللوحة والصفوف مستطيلة والمقياس صحيح
    موجب أقرب جار، إطارات المؤثرات الإجرائية
    مولّدة لا مرسومة وميضًا أو حلقة أو انفجارًا من
    إطارات ومقاس وألوان معلنة والإطارات المتتالية
    تختلف فعلًا، جودة اللوحة مقاسة والألوان
    المستعملة داخل سقفها المعلن ولا مداخل لوحة
    ميتة والبكسلات المعزولة المفردة محسوبة ضد
    سقفها، البلاط السلس يلتف فعلًا وفروق بكسلات
    الحواف يمينًا ويسارًا وأعلى وأسفل مقاسة، بيان
    الأوامر مقروء آليًا ودقيق والأوامر المعلنة
    تطابق جدول أوامر البوابة نفسه وكل أمر بوسائطه
    ومخرجاته، الوصفة نفسها البكسلات نفسها
    والسبرايت وورقة المؤثرات يعاد تصييرهما مطابقين
    بايتًا وبصمة الوصفة تعاد من JSON القانوني،
    عقد MIT ولا كود ولا وصفة ولا أصل مدمج أو
    منسوخ، التصيير والفحوص محليًا وبلا حساب ولا
    قياس ولا مولّد مستضاف، السبرايت وورقة
    المؤثرات يُشحنان حرفيًا مبصومين والتجميع يُشحن
    حرفيًا مبصومًا والبصمات تعاد من البايتات
    الحقيقية)؛ أدوات المضيف ووصفاته وأصوله
    (Tolgrim-arch/PixelAI-Tools، MIT كما دوّنها
    القلم، عقد فقط) تبقى خارجًا."""
    return _gate_coverage(PIXFORGE_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in PIXFORGE_GUARANTEES])


def _handler(payload):
    """حكم film.pixforge على حزمة معلنة.

    بحمولة فيها title وrecipe بلا rendered يُجمَّع
    العقد هنا أولًا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")؛ حزمة
    داخل مفتاح bundle تُفك أولًا."""
    if not isinstance(payload, dict):
        raise ValueError("pixforge needs a dict payload")
    bundle = dict(payload.get("bundle") or payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("recipe") is None:
            raise ValueError(
                "pixforge needs rendered, or title+recipe")
        bundle["rendered"] = _pixforge_compile_bundle(bundle)
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = pixforge_report(pixforge_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة سبرايتات من وصفات قابلة لإعادة الإنتاج: السبرايت وصفة JSON لوحة وشبكة وكل رمز شبكة يُحلّ في اللوحة والصفوف مستطيلة والمقياس صحيح موجب أقرب جار، وإطارات المؤثرات الإجرائية مولّدة لا مرسومة وميضًا أو حلقة أو انفجارًا من إطارات ومقاس وألوان معلنة والإطارات المتتالية تختلف فعلًا، وجودة اللوحة مقاسة والألوان المستعملة داخل سقفها المعلن ولا مداخل لوحة ميتة والبكسلات المعزولة المفردة محسوبة ضد سقفها، والبلاط السلس يلتف فعلًا وفروق بكسلات الحواف يمينًا ويسارًا وأعلى وأسفل مقاسة، وبيان الأوامر مقروء آليًا ودقيق والأوامر المعلنة تطابق جدول أوامر البوابة نفسه وكل أمر بوسائطه ومخرجاته، والوصفة نفسها البكسلات نفسها والسبرايت وورقة المؤثرات يعاد تصييرهما مطابقين بايتًا وبصمة الوصفة تعاد من JSON القانوني، وعقد MIT ولا كود ولا وصفة ولا أصل مدمج أو منسوخ، والتصيير والفحوص محليًا وبلا حساب ولا قياس عن بُعد ولا مولّد مستضاف، والسبرايت وورقة المؤثرات والتجميع يُشحنون حرفيًا مبصومين والبصمات تعاد من البايتات الحقيقية وبيان وتصدير JSON وCSV قبل الشحن (pixforge sprite recipe palette grid vfx sparkle ring burst tile seam commands manifest isolated deterministic)',
        'board{name}, licence, title, stem, recipe, vfx, tile, commands, renderer, pixforge_licence, account, telemetry, api_key, remote_asset, measures, recipe_hash, outputs, compile_hash, rendered? | title+recipe, accepted?'),
}


def pixforge_demo_bundle():
    # فانوس ميناء ووميض مؤثرات وبلاط سلس الدرز،
    # كلها من وصفات — لا أصل مرسوم في أي مكان.
    palette = {
        ".": [0, 0, 0, 0], "K": [40, 32, 24, 255],
        "R": [150, 40, 60, 255], "r": [110, 30, 45, 255],
        "G": [200, 160, 40, 255], "Y": [255, 220, 120, 255],
        "W": [250, 244, 230, 255]}
    grid = [
        "....KKKK....",
        "...KGGGGK...",
        "..KRRRRRRK..",
        ".KRYYYYYYRK.",
        ".KRYWWWWYRK.",
        ".KRYWKKWYRK.",
        ".KRYWWWWYRK.",
        ".KRYYYYYYRK.",
        "..KRRrrRRK..",
        "...KGGGGK...",
        "....KGGK....",
        "...KK..KK..."]
    tile_palette = {"a": [90, 130, 80, 255],
                    "b": [70, 110, 65, 255],
                    "c": [120, 160, 95, 255]}
    # الحواف المتقابلة متساوية بالبناء: النمط دالة
    # في x*(w-1-x) وy*(h-1-y)، صفر عند الحافتين.
    tile_grid = [
        "aabaabaa",
        "aabaabaa",
        "bbcbbcbb",
        "aabaabaa",
        "aabaabaa",
        "bbcbbcbb",
        "aabaabaa",
        "aabaabaa"]
    bundle = {
        "board": {"name": "pixforge-lantern-demo"},
        "licence": "contract-only",
        "title": "pixforge-lantern-demo",
        "stem": "pixforge/lantern",
        "recipe": {"palette": palette, "grid": grid,
                   "scale": 8, "max_colours": 7,
                   "max_isolated": 4},
        "vfx": {"kind": "sparkle", "frames": 8, "size": 24,
                "scale": 4,
                "core": [255, 240, 190, 255],
                "edge": [230, 140, 40, 255]},
        "tile": {"palette": tile_palette, "grid": tile_grid},
        "commands": [dict(c) for c in PIXFORGE_COMMANDS],
        "renderer": "pixforge-local",
        "pixforge_licence": {"code": "MIT",
                             "assets_bundled": False},
        "account": None, "telemetry": None,
        "api_key": None, "remote_asset": None}
    measured = pixforge_measure(bundle)
    bundle["measures"] = {k: measured[k]
                          for k in PIXFORGE_MEASURE_KEYS}
    bundle["recipe_hash"] = pixforge_recipe_hash(bundle)
    bundle["outputs"] = pixforge_outputs(bundle)
    compiled = _pixforge_compile_bundle(bundle)
    bundle["compile_hash"] = compiled["compile_hash"]
    bundle["rendered"] = compiled
    return bundle
