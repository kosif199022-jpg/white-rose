"""
بوابة مسرح ورقة سبرايت ومقاطع
(film.sheetstage).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``sheetstage`` في القلم الحي: أفكار سير عمل
مدروسة 2026-12-13 من
NO6KIKO/gorest-2d-animation-spritesheet-generator
(MIT كما دوّنها القلم من كتابات الويب — صور مرجعية
تصبح أوراق سبرايت من 12/16 إطارًا تُركَّب في مشاهد
قابلة للمعاينة، ببيانات وصفية قابلة للتحرير: دور
الأصل واسم المقطع ونوع المشغّل وحالة اللعبة
والاتجاه ونمط الحلقة والوسوم؛ التطبيق ومشغّله
الوكيل وأي توليد سحابي تبقى خارجًا، عقد فقط). لا
كود ولا مواصفة ولا رسم منسوخ عدا بيانات الإثبات
الاصطناعية نفسها التي هي العقد. البوابة تقطّع فعلًا
شبكة الورقة المعلنة إلى إطارات، وتحلّ إطار كل
مقطع عند زمن من نمط حلقته (loop يلفّ وonce يثبّت
وpingpong يعكس)، وتركّب المواضع على مسرح بترتيب
z مع ألفا، وتقيس التغطية والتداخل وسلوك الحلقات
بكسلًا ببكسل. حقل رخصة الكود في حزمة القلم
(``licence`` قاموس) يُحمل هنا باسم
``sheetstage_licence`` لأن ``licence`` في نمط
الوردة هو عقد النقل نفسه؛ تصدير JSON بصيغة حزمة
القلم يعيد التسمية، ولا تتغير أي بصمة إثبات.

الفرق عن القدرات القريبة (تحقّق من
capabilities.json: لا مكافئ مسجّل):
``film.cosprite`` و``film.sprite_manifest`` دفاتر
وبيانات سبرايت، و``film.flipbook`` استيراد إطارات
مرقّمة، و``film.atlaspack`` حزم أطلس؛ sheetstage
تقطّع ورقة معلنة وتحلّ توقيت مقاطعها الوصفية
وتركّب مشهد معاينة على مسرح وتقيسه.

- :func:`sheetstage_frame_pixels` بكسلات إطار واحد.
- :func:`sheetstage_frame_at` إطار مقطع عند زمن.
- :func:`sheetstage_scene_pixels` بكسلات المشهد.
- :func:`sheetstage_sheet_pixels` بكسلات الورقة.
- :func:`sheetstage_scene_bytes` مشهد PNG الحقيقي.
- :func:`sheetstage_sheet_bytes` ورقة PNG الحقيقية.
- :func:`sheetstage_spec_text` مواصفة JSON القانونية.
- :func:`sheetstage_measure` قياسات التركيب والحلقات.
- :func:`sheetstage_outputs` المخرجات وبصماتها.
- :func:`sheetstage_compile` تجميع العقد وحكمه.
- :func:`sheetstage_manifest_text` بيان العقد.
- :func:`sheetstage_export_json_text` تصدير JSON.
- :func:`sheetstage_export_csv_text` تصدير CSV.
- :func:`sheetstage_demo_bundle` حزمة العرض الواقعية.
البوابة ``sheetstage_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, stem, sheet,
palette, frames, clips, stage, placements,
sample_times, constraints, renderer,
sheetstage_licence, account, telemetry, api_key,
remote_asset, measures, outputs, compile_hash,
rendered, status, accepted} بعشر ضمانات.
الإعفاءات بكود دقيق + سبب. الفحص مربوط بمصنع
``gate_check_fn`` المشترك، ومساعد البصمة مربوط
بالمشترك. تحذيران خاصان بالوردة: أرضية مقاطع
معلنة أدنى من عدد المقاطع المقاس فعلًا تترك مقاطع
بلا حاجة فتحذّر، وسقف تداخل معلن فوق ربع المسرح
يسمح بدفن واسع فتحذّر (القلم لا تحذير عنده؛
موثّقان، ولا يغيّران حقائق الإثبات الجيدة/السيئة).

حد صريح: مضيف
NO6KIKO/gorest-2d-animation-spritesheet-generator
(MIT كما دوّنها القلم، عقد فقط) وتطبيقه ومشغّله
وتوليده السحابي وعيناته ورسمه تبقى خارجًا؛
البوابة تقطّع وتوقّت وتركّب وتحكم هنا محليًا فقط،
ولا يُدّعى أن المضيف شُغّل.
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

CAPABILITY = "film.sheetstage"

SHEETSTAGE_GUARANTEES = (
    ("slice", "the sheet is sliced on its declared grid: "
     "every frame is cell_w x cell_h, frames fill the grid "
     "row by row, palette chars resolve, '.' is empty"),
    ("metadata", "every clip declares role, name, trigger, "
     "state, direction, loop mode, fps and tags; names are "
     "unique and every referenced frame exists"),
    ("timing", "frame-at-time follows the loop mode exactly: "
     "loop wraps at the clip duration, once clamps on the "
     "last frame, pingpong reverses without repeating the "
     "end frames"),
    ("composite", "placements composite onto the stage in "
     "ascending z with per-pixel alpha over the declared "
     "background; later (higher) placements win overlaps"),
    ("measure", "coverage, overlap, distinct frames shown "
     "and per-sample opaque pixels are measured from the "
     "real composite, not declared"),
    ("limits", "declared limits are measured: clips at or "
     "above their floor, coverage at or above its floor, "
     "overlap at or under its ceiling"),
    ("deterministic", "compositing the same sheet twice "
     "gives byte-identical scene, sheet and spec outputs"),
    ("licence", "contract MIT; no code or art bundled or "
     "copied"),
    ("local", "slicing, timing, compositing and checks run "
     "locally; no account, telemetry or hosted generator"),
    ("ship", "scene, sheet and spec shipped verbatim and "
     "hashed; hashes recompute from the real bytes"))
SHEETSTAGE_STATUSES = ("completed", "failed")
SHEETSTAGE_LOCAL = ("local", "mock", "living-pen",
                    "sheetstage-local", "browser-local")
_LOOP_MODES = ("loop", "once", "pingpong")
_DIRECTIONS = ("left", "right", "up", "down", "none")

_sheetstage_hash = _gate_hash


def _colour(value, what):
    if (not isinstance(value, (list, tuple)) or len(value) != 4
            or any(isinstance(c, bool) or not isinstance(c, int)
                   or c < 0 or c > 255 for c in value)):
        raise ValueError("%s %r; RGBA ints 0-255 only"
                         % (what, value))
    return tuple(value)


def _int(value, what, lo, hi):
    if (isinstance(value, bool) or not isinstance(value, int)
            or not lo <= value <= hi):
        raise ValueError("%s %r; int %d-%d only"
                         % (what, value, lo, hi))
    return value


def _number(value, what, lo, hi):
    if (isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not lo <= value <= hi):
        raise ValueError("%s %r; number %s-%s only"
                         % (what, value, lo, hi))
    return float(value)


def _parse_sheet(bundle):
    sheet = bundle.get("sheet") or {}
    dims = {key: _int(sheet.get(key), "sheet." + key, 1, top)
            for key, top in (("cols", 16), ("rows", 16),
                             ("cell_w", 64), ("cell_h", 64))}
    palette = {}
    for key, value in (bundle.get("palette") or {}).items():
        if not isinstance(key, str) or len(key) != 1 \
                or key == ".":
            raise ValueError("palette key %r; one char, "
                             "not '.'" % (key,))
        palette[key] = _colour(value, "palette[%s]" % key)
    if not palette:
        raise ValueError("palette must declare colours")
    frames = bundle.get("frames") or []
    want = dims["cols"] * dims["rows"]
    if len(frames) != want:
        raise ValueError("frames %d; sheet grid %dx%d needs "
                         "%d" % (len(frames), dims["cols"],
                                 dims["rows"], want))
    grids = []
    for i, frame in enumerate(frames):
        if not isinstance(frame, (list, tuple)) \
                or len(frame) != dims["cell_h"]:
            raise ValueError("frame %d must be %d rows"
                             % (i, dims["cell_h"]))
        grid = []
        for row in frame:
            if not isinstance(row, str) \
                    or len(row) != dims["cell_w"]:
                raise ValueError("frame %d row %r; %d chars"
                                 % (i, row, dims["cell_w"]))
            unknown = [ch for ch in row
                       if ch != "." and ch not in palette]
            if unknown:
                raise ValueError("frame %d char %r not "
                                 "in palette" % (i, unknown[0]))
            grid.append(row)
        if all(ch == "." for row in grid for ch in row):
            raise ValueError("frame %d is fully empty" % i)
        grids.append(grid)
    return dims, palette, grids


def _parse_clips(bundle, frame_count):
    clips = bundle.get("clips") or []
    if not clips:
        raise ValueError("at least one clip required")
    parsed, seen = [], set()
    for clip in clips:
        name = clip.get("name")
        for field in ("role", "name", "trigger", "state"):
            if not str(clip.get(field) or "").strip():
                raise ValueError("clip %r missing %s metadata"
                                 % (name, field))
        if name in seen:
            raise ValueError("clip name %r duplicated" % name)
        seen.add(name)
        if clip.get("direction") not in _DIRECTIONS:
            raise ValueError("clip %s direction %r; one of %s"
                             % (name, clip.get("direction"),
                                _DIRECTIONS))
        if clip.get("loop") not in _LOOP_MODES:
            raise ValueError("clip %s loop %r; one of %s"
                             % (name, clip.get("loop"),
                                _LOOP_MODES))
        fps = _number(clip.get("fps"),
                      "clip %s fps" % name, 0.1, 60)
        idx = clip.get("frames") or []
        if not idx or any(isinstance(i, bool)
                          or not isinstance(i, int)
                          or not 0 <= i < frame_count
                          for i in idx):
            raise ValueError("clip %s frames %r; valid frame "
                             "indices only" % (name, idx))
        tags = clip.get("tags")
        if not isinstance(tags, (list, tuple)) or not tags \
                or any(not str(t).strip() for t in tags):
            raise ValueError("clip %s tags must be non-empty"
                             % name)
        parsed.append({
            "role": clip["role"], "name": name,
            "trigger": clip["trigger"], "state": clip["state"],
            "direction": clip["direction"],
            "loop": clip["loop"], "fps": fps,
            "frames": list(idx), "tags": list(tags)})
    return parsed


def _spec(bundle):
    dims, palette, grids = _parse_sheet(bundle)
    clips = _parse_clips(bundle, len(grids))
    by_name = {c["name"]: c for c in clips}
    stage = bundle.get("stage") or {}
    stage_w = _int(stage.get("w"), "stage.w", 1, 512)
    stage_h = _int(stage.get("h"), "stage.h", 1, 512)
    scale = _int(stage.get("scale"), "stage.scale", 1, 16)
    bg = _colour(stage.get("bg"), "stage.bg")
    placements = bundle.get("placements") or []
    if not placements:
        raise ValueError("at least one placement required")
    places = []
    for p in placements:
        if p.get("clip") not in by_name:
            raise ValueError("placement clip %r unknown"
                             % (p.get("clip"),))
        places.append({
            "clip": p["clip"],
            "x": _int(p.get("x"), "placement.x",
                      -dims["cell_w"], stage_w),
            "y": _int(p.get("y"), "placement.y",
                      -dims["cell_h"], stage_h),
            "z": _int(p.get("z"), "placement.z", -100, 100),
            "at_s": _number(p.get("at_s", 0),
                            "placement at_s", 0, 3600)})
    times = bundle.get("sample_times") or []
    if not times:
        raise ValueError("sample_times must be seconds >= 0")
    times = [_number(t, "sample_times", 0, 3600)
             for t in times]
    return {"dims": dims, "palette": palette, "grids": grids,
            "clips": clips, "by_name": by_name,
            "stage_w": stage_w, "stage_h": stage_h,
            "scale": scale, "bg": bg, "places": places,
            "times": times}


def sheetstage_frame_pixels(bundle, index):
    """بكسلات إطار واحد: شبكة cell_h x cell_w RGBA."""
    spec = _spec(bundle)
    if not 0 <= index < len(spec["grids"]):
        raise ValueError("frame index %r out of range"
                         % (index,))
    palette = spec["palette"]
    return [[(0, 0, 0, 0) if ch == "." else palette[ch]
             for ch in row]
            for row in spec["grids"][index]]


def _frame_index_at(clip, t):
    """موضع داخل frames المقطع عند زمن محلي t."""
    n = len(clip["frames"])
    step = int(math.floor(max(0.0, t) * clip["fps"] + 1e-9))
    mode = clip["loop"]
    if mode == "loop":
        return step % n
    if mode == "once":
        return min(step, n - 1)
    if n == 1:
        return 0
    period = 2 * n - 2
    pos = step % period
    return pos if pos < n else period - pos


def sheetstage_frame_at(bundle, clip_name, t):
    """مؤشر إطار الورقة الذي يعرضه مقطع عند زمن محلي."""
    clip = _spec(bundle)["by_name"].get(clip_name)
    if clip is None:
        raise ValueError("clip %r unknown" % (clip_name,))
    return clip["frames"][_frame_index_at(clip, t)]


def _composite(spec, t):
    scale = spec["scale"]
    stage_w, stage_h = spec["stage_w"], spec["stage_h"]
    pixels = [[spec["bg"]] * (stage_w * scale)
              for _ in range(stage_h * scale)]
    cover = [[0] * stage_w for _ in range(stage_h)]
    shown = []
    for place in sorted(spec["places"], key=lambda q: q["z"]):
        clip = spec["by_name"][place["clip"]]
        local = t - place["at_s"] if t >= place["at_s"] else 0
        frame = clip["frames"][_frame_index_at(clip, local)]
        shown.append(frame)
        for cy, row in enumerate(spec["grids"][frame]):
            for cx, ch in enumerate(row):
                if ch == ".":
                    continue
                sx, sy = place["x"] + cx, place["y"] + cy
                if not (0 <= sx < stage_w
                        and 0 <= sy < stage_h):
                    continue
                cover[sy][sx] += 1
                src = spec["palette"][ch]
                alpha = src[3] / 255.0
                for py in range(scale):
                    line = pixels[sy * scale + py]
                    for px in range(scale):
                        dst = line[sx * scale + px]
                        line[sx * scale + px] = tuple(
                            int(round(src[i] * alpha
                                      + dst[i] * (1 - alpha)))
                            for i in range(3)) + (255,)
    return pixels, cover, shown


def sheetstage_scene_pixels(bundle, t=None):
    """المشهد المركّب عند أول زمن عينة أو عند t."""
    spec = _spec(bundle)
    return _composite(spec,
                      spec["times"][0] if t is None else t)[0]


def sheetstage_sheet_pixels(bundle):
    """الورقة كلها: الإطارات بترتيب الصفوف مكبّرة."""
    spec = _spec(bundle)
    dims, scale = spec["dims"], spec["scale"]
    width = dims["cols"] * dims["cell_w"] * scale
    height = dims["rows"] * dims["cell_h"] * scale
    pixels = [[(0, 0, 0, 0)] * width for _ in range(height)]
    for i, grid in enumerate(spec["grids"]):
        ox = (i % dims["cols"]) * dims["cell_w"]
        oy = (i // dims["cols"]) * dims["cell_h"]
        for cy, row in enumerate(grid):
            for cx, ch in enumerate(row):
                if ch == ".":
                    continue
                colour = spec["palette"][ch]
                for py in range(scale):
                    line = pixels[(oy + cy) * scale + py]
                    for px in range(scale):
                        line[(ox + cx) * scale + px] = colour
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


def sheetstage_scene_bytes(bundle):
    """مشهد PNG الحقيقي."""
    return _png(sheetstage_scene_pixels(bundle))


def sheetstage_sheet_bytes(bundle):
    """ورقة PNG الحقيقية."""
    return _png(sheetstage_sheet_pixels(bundle))


def sheetstage_spec_text(bundle):
    """مواصفة JSON القانونية: ورقة ولوحة وإطارات
    ومقاطع ومسرح ومواضع وأزمنة وحدود."""
    body = {key: bundle.get(key) for key in (
        "title", "sheet", "palette", "frames", "clips",
        "stage", "placements", "sample_times", "constraints")}
    return json.dumps(body, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def sheetstage_measure(bundle):
    """قياسات معادة من التركيب الحقيقي عند كل زمن
    عينة: أبعاد وإطارات ومقاطع ومواضع ومعتمات
    وتغطية وتداخل وإطارات مميزة ونجاح الحلقات ووسوم."""
    spec = _spec(bundle)
    dims = spec["dims"]
    opaque, overlap_max, distinct = [], 0, set()
    for t in spec["times"]:
        _px, cover, shown = _composite(spec, t)
        distinct.update(shown)
        opaque.append(sum(1 for row in cover for c in row if c))
        overlap_max = max(
            overlap_max,
            sum(1 for row in cover for c in row if c > 1))
    cells = spec["stage_w"] * spec["stage_h"]
    ok = {"loop": 0, "once": 0, "pingpong": 0}
    for clip in spec["clips"]:
        n = len(clip["frames"])
        dur = n / clip["fps"]
        if clip["loop"] == "loop":
            good = all(
                _frame_index_at(clip, t)
                == _frame_index_at(clip, t + dur)
                for t in (0.0, dur / 3, dur / 2))
        elif clip["loop"] == "once":
            good = _frame_index_at(clip, dur * 10) == n - 1
        else:
            seq = [_frame_index_at(clip, k / clip["fps"])
                   for k in range(2 * n)]
            good = n == 1 or (seq[n] == n - 2
                              and seq[2 * n - 2] == 0)
        ok[clip["loop"]] += 1 if good else 0
    return {
        "sheet_cols": dims["cols"], "sheet_rows": dims["rows"],
        "cell_w": dims["cell_w"], "cell_h": dims["cell_h"],
        "frames": len(spec["grids"]),
        "clips": len(spec["clips"]),
        "placements": len(spec["places"]),
        "samples": len(spec["times"]),
        "stage_w": spec["stage_w"], "stage_h": spec["stage_h"],
        "scale": spec["scale"],
        "opaque_min": min(opaque), "opaque_max": max(opaque),
        "coverage_pct": int(round(
            100 * max(opaque) / cells)),
        "overlap_max": overlap_max,
        "overlap_pct": int(round(100 * overlap_max / cells)),
        "distinct_frames_shown": len(distinct),
        "loop_clips_ok": ok["loop"],
        "once_clips_ok": ok["once"],
        "pingpong_clips_ok": ok["pingpong"],
        "tags": sum(len(c["tags"]) for c in spec["clips"]),
        "img_w": spec["stage_w"] * spec["scale"],
        "img_h": spec["stage_h"] * spec["scale"]}


def sheetstage_outputs(bundle):
    """مشهد وورقة ومواصفة، بصمات معادة من البايتات
    والنصوص الحقيقية."""
    stem = bundle.get("stem") or "project"
    return {
        "scene": {"file": stem + "_scene.png",
                  "hash": _sheetstage_hash(
                      sheetstage_scene_bytes(bundle).hex())},
        "sheet": {"file": stem + "_sheet.png",
                  "hash": _sheetstage_hash(
                      sheetstage_sheet_bytes(bundle).hex())},
        "spec": {"file": stem + "_spec.json",
                 "hash": _sheetstage_hash(
                     sheetstage_spec_text(bundle))}}


def sheetstage_compile(title, bundle):
    """تجميع العقد: إطارات ومقاطع وتغطية ومميزة."""
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    m = sheetstage_measure(bundle)
    body = {"title": title, "frames": m["frames"],
            "clips": m["clips"],
            "coverage_pct": m["coverage_pct"],
            "distinct_frames_shown":
                m["distinct_frames_shown"],
            "outputs": {k: v["file"] for k, v in
                        sheetstage_outputs(bundle).items()}}
    body["compile_hash"] = _sheetstage_hash(body)
    return body


def _sheetstage_compile_bundle(b):
    return sheetstage_compile(b.get("title"), b)


def sheetstage_manifest_text(bundle):
    """بيان العقد: إطارات ومقاطع وتغطية ومخرجات."""
    compiled = _sheetstage_compile_bundle(bundle)
    outputs = sheetstage_outputs(bundle)
    lines = ["sheetstage %s" % compiled["title"],
             "frames %d clips %d coverage_pct %d distinct %d"
             % (compiled["frames"], compiled["clips"],
                compiled["coverage_pct"],
                compiled["distinct_frames_shown"])]
    for name in sorted(outputs):
        lines.append("%s %s %s" % (name, outputs[name]["file"],
                                   outputs[name]["hash"]))
    lines.append("compile %s" % compiled["compile_hash"])
    return "\n".join(lines) + "\n"


def sheetstage_export_json_text(bundle):
    """تصدير JSON للحزمة كما أُعطيت."""
    return json.dumps(bundle, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def sheetstage_export_csv_text(bundle):
    """تصدير CSV للقياسات المعادة."""
    m = sheetstage_measure(bundle)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["measure", "value"])
    for key in sorted(m):
        writer.writerow([key, m[key]])
    return buf.getvalue()


_METADATA_WORDS = ("clip", "metadata", "duplicated",
                   "direction", "loop", "fps", "tags")


def _sheetstage_raw_findings(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message,
                         "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("sheetstage-invalid-input", "error",
            "sheetstage bundle must be a dict",
            "declare a sheetstage bundle", "local")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("sheetstage-board-undeclared", "error",
            "sheetstage name not declared",
            "declare board {name}", "local")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("sheetstage-licence", "error",
            "licence %r is not contract-only "
            "(NO6KIKO/gorest-2d-animation-spritesheet-"
            "generator, MIT as Pen documented 2026-12-13; "
            "spritesheets composited into preview scenes "
            "with editable clip metadata; house pattern "
            "contract-only, host app/agent/cloud outside, "
            "no code or art copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied",
            "licence")
    try:
        m = sheetstage_measure(d)
        clips = _spec(d)["clips"]
    except (ValueError, TypeError, IndexError,
            KeyError) as exc:
        meta = any(word in str(exc)
                   for word in _METADATA_WORDS)
        add("sheetstage-metadata" if meta
            else "sheetstage-slice", "error",
            "sheet does not stage: %s" % exc,
            "declare clips with full metadata"
            if meta else
            "declare a sheet the grid can slice",
            "metadata" if meta else "slice")
        return findings, isinstance(d.get("rendered"), dict), \
            False, {}
    declared = d.get("measures") or {}
    for key in sorted(m):
        if declared.get(key) != m[key]:
            add("sheetstage-measure", "error",
                "measures declare %s=%r, scene measures %r"
                % (key, declared.get(key), m[key]),
                "ship the recomputed measures", "measure")
    for mode, key in (("loop", "loop_clips_ok"),
                      ("once", "once_clips_ok"),
                      ("pingpong", "pingpong_clips_ok")):
        want = sum(1 for c in clips if c["loop"] == mode)
        if m[key] != want:
            add("sheetstage-timing", "error",
                "%s clips ok %d of %d; frame-at-time "
                "breaks the loop mode" % (mode, m[key], want),
                "follow the loop mode exactly", "timing")
    if m["distinct_frames_shown"] < 2:
        add("sheetstage-composite", "error",
            "only %d distinct frame shown; the preview "
            "never animates" % m["distinct_frames_shown"],
            "show at least two distinct frames", "composite")
    if not m["opaque_max"]:
        add("sheetstage-composite", "error",
            "scene composites to nothing",
            "composite placements onto the stage",
            "composite")
    limits = d.get("constraints") or {}
    floor = limits.get("min_clips")
    if floor is None or m["clips"] < int(floor):
        add("sheetstage-limits", "error",
            "clips %d, floor %r" % (m["clips"], floor),
            "declare enough clips", "limits")
    elif int(floor) < m["clips"]:
        add("sheetstage-loose-clips", "warning",
            "clips floor %s is below the %d clips "
            "measured; a tight floor keeps every clip "
            "accounted for" % (floor, m["clips"]),
            "declare the measured clip count as the "
            "floor or accept the slack", "limits")
    cfloor = limits.get("min_coverage_pct")
    if cfloor is None or m["coverage_pct"] < int(cfloor):
        add("sheetstage-limits", "error",
            "coverage %d%%, floor %r"
            % (m["coverage_pct"], cfloor),
            "cover more of the stage", "limits")
    cap = limits.get("max_overlap_pct")
    if cap is None or m["overlap_pct"] > int(cap):
        add("sheetstage-limits", "error",
            "overlap %d%%, ceiling %r; spread the "
            "placements" % (m["overlap_pct"], cap),
            "spread the placements", "limits")
    elif int(cap) > 25:
        add("sheetstage-loose-overlap", "warning",
            "overlap ceiling %s%% lets placements bury "
            "over a quarter of the stage (%d%% measured); "
            "a tight ceiling keeps the preview readable"
            % (cap, m["overlap_pct"]),
            "declare a tighter overlap ceiling or accept "
            "the slack", "limits")
    try:
        if sheetstage_scene_bytes(d) \
                != sheetstage_scene_bytes(d) \
                or sheetstage_sheet_bytes(d) \
                != sheetstage_sheet_bytes(d) \
                or sheetstage_spec_text(d) \
                != sheetstage_spec_text(d):
            add("sheetstage-deterministic", "error",
                "re-composite differs; same sheet must "
                "give same bytes",
                "make slicing and compositing "
                "deterministic", "deterministic")
    except (ValueError, TypeError, IndexError,
            KeyError) as exc:
        add("sheetstage-deterministic", "error",
            "sheet does not re-composite: %s" % exc,
            "composite the scene and sheet locally",
            "deterministic")
    sheetstage_licence = d.get("sheetstage_licence") or {}
    if sheetstage_licence.get("code") != "MIT":
        add("sheetstage-licence", "error",
            "sheetstage licence %r; contract is MIT"
            % (sheetstage_licence,),
            "declare the MIT contract", "licence")
    if sheetstage_licence.get("assets_bundled"):
        add("sheetstage-licence", "error",
            "code/art assets bundled; the gate carries "
            "the contract, not the art",
            "bundle no code or art", "licence")
    try:
        outputs = sheetstage_outputs(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("sheetstage-invalid-input", "error", str(exc),
            "declare a bundle outputs can hold", "ship")
        outputs = {}
    declared_out = d.get("outputs") or {}
    for kind in ("scene", "sheet", "spec"):
        got = declared_out.get(kind) or {}
        want = outputs.get(kind) or {}
        if got.get("file") != want.get("file"):
            add("sheetstage-ship", "error",
                "%s output %r, gate writes %r"
                % (kind, got.get("file"), want.get("file")),
                "write scene, sheet and spec", "ship")
        elif got.get("hash") != want.get("hash"):
            add("sheetstage-ship", "error",
                "%s hash does not recompute from the "
                "real bytes" % kind,
                "ship the recomputed output hashes", "ship")
    if d.get("renderer") not in SHEETSTAGE_LOCAL:
        add("sheetstage-local", "error",
            "renderer %r is not local" % d.get("renderer"),
            "slice and composite locally", "local")
    for key in ("account", "telemetry", "api_key",
                "remote_asset"):
        if d.get(key):
            add("sheetstage-local", "error",
                "%s %r declared; local means local"
                % (key, d.get(key)),
                "drop account, telemetry and remote assets",
                "local")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        compiled = _sheetstage_compile_bundle(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("sheetstage-invalid-input", "error", str(exc),
            "declare a bundle the compiler can hold", "ship")
        compiled = None
    if compiled is not None:
        facts = {"frames": compiled["frames"],
                 "clips": compiled["clips"],
                 "coverage_pct": compiled["coverage_pct"],
                 "distinct_frames_shown":
                     compiled["distinct_frames_shown"],
                 "compile_hash": compiled["compile_hash"],
                 "sheetstage_ready": not any(
                     f["severity"] == "error"
                     for f in findings)}
        if d.get("compile_hash") is not None \
                and compiled["compile_hash"] \
                != d["compile_hash"]:
            add("sheetstage-ship", "error",
                "compile hash does not recompute",
                "ship the recomputed compile", "ship")
            facts["sheetstage_ready"] = False
        if complete:
            if rendered != compiled:
                add("sheetstage-rendered-mismatch", "error",
                    "rendered sheetstage compile differs "
                    "from sheetstage_compile output",
                    "ship sheetstage_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in SHEETSTAGE_STATUSES:
        add("sheetstage-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "ship")
    elif status == "failed":
        add("sheetstage-output-failed", "error",
            "sheetstage marked failed",
            "recompile the scene; do not ship", "ship")
    return findings, complete, verified, facts


def _sheetstage_evaluate(d):
    raw, complete, verified, facts = \
        _sheetstage_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "sheetstage-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without "
                            "a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "sheetstage-accept-unknown-code",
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


def _sheetstage_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("sheetstage bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "stem", "sheet",
            "palette", "frames", "clips", "stage",
            "placements", "sample_times", "constraints",
            "renderer", "sheetstage_licence", "account",
            "telemetry", "api_key", "remote_asset",
            "measures", "outputs", "compile_hash")}
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def sheetstage_plan(d):
    """تخطّط بوابة sheetstage: board/licence/title/stem/
    sheet/palette/frames/clips/stage/placements/
    sample_times/constraints/renderer/
    sheetstage_licence + rendered/status/accepted.
    الجاهزية تحتاج صفر أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("sheetstage", _sheetstage_normalise,
                      _sheetstage_evaluate, d)


sheetstage_check = _gate_check_fn(
    "sheetstage", "a", _sheetstage_evaluate,
    "sheetstage_coverage",
    doc="تتحقق من قاموس :func:`sheetstage_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


sheetstage_report = _gate_report_fn(
    "sheetstage", sheetstage_check,
    doc="نتيجة البوابة + عدّات لكل كود.")


def sheetstage_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة
    sheetstage الخاصة (الكود ثم الشدة بين قوسين)."""
    result = sheetstage_check(plan)
    lines = ["sheetstage: %d error(s), %d warning(s), "
             "sheetstage_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["sheetstage_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"],
                                     f["severity"],
                                     f["message"]))
    return "\n".join(lines)


def sheetstage_coverage():
    """ضمانات sheetstage العشر، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تعيد الحساب
    بنفسها (الورقة مقطّعة على شبكتها المعلنة وكل
    إطار cell_w x cell_h والإطارات تملأ الشبكة
    صفًا صفًا ورموز اللوحة تُحلّ والنقطة فارغة، كل
    مقطع يعلن الدور والاسم والمشغّل والحالة
    والاتجاه ونمط الحلقة وfps والوسوم والأسماء
    فريدة وكل إطار مرجعي موجود، إطار الزمن يتبع
    نمط الحلقة بالضبط فloop يلفّ عند مدة المقطع
    وonce يثبّت على الإطار الأخير وpingpong يعكس
    دون تكرار إطاري الطرفين، المواضع تُركَّب على
    المسرح بz صاعد وألفا لكل بكسل فوق الخلفية
    المعلنة والمواضع الأعلى تكسب التداخلات،
    التغطية والتداخل والإطارات المميزة المعروضة
    والمعتمات لكل عينة مقاسة من التركيب الحقيقي
    لا معلنة، الحدود المعلنة مقاسة والمقاطع عند
    أرضيتها أو فوقها والتغطية عند أرضيتها أو فوقها
    والتداخل عند سقفه أو تحته، تركيب الورقة نفسها
    مرتين يعطي مشهدًا وورقة ومواصفة مطابقة بايتًا،
    عقد MIT ولا كود ولا رسم مدمج أو منسوخ،
    التقطيع والتوقيت والتركيب والفحوص محليًا وبلا
    حساب ولا قياس ولا مولّد مستضاف، المشهد
    والورقة والمواصفة تُشحن حرفيًا مبصومة والبصمات
    تعاد من البايتات الحقيقية)؛ تطبيق المضيف
    ومشغّله وتوليده السحابي ورسمه
    (NO6KIKO/gorest-2d-animation-spritesheet-
    generator، MIT كما دوّنها القلم، عقد فقط)
    تبقى خارجًا."""
    return _gate_coverage(SHEETSTAGE_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in SHEETSTAGE_GUARANTEES])


def _handler(payload):
    """حكم film.sheetstage على حزمة معلنة.

    بحمولة فيها title وframes بلا rendered يُجمَّع
    العقد هنا أولًا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")؛ حزمة
    داخل مفتاح bundle تُفك أولًا."""
    if not isinstance(payload, dict):
        raise ValueError("sheetstage needs a dict payload")
    bundle = dict(payload.get("bundle") or payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("frames") is None:
            raise ValueError(
                "sheetstage needs rendered, or title+frames")
        bundle["rendered"] = _sheetstage_compile_bundle(bundle)
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = sheetstage_report(sheetstage_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة مسرح ورقة سبرايت ومقاطع: الورقة مقطّعة على شبكتها المعلنة وكل إطار cell_w x cell_h والإطارات تملأ الشبكة صفًا صفًا ورموز اللوحة تُحلّ والنقطة فارغة، وكل مقطع يعلن الدور والاسم والمشغّل والحالة والاتجاه ونمط الحلقة وfps والوسوم والأسماء فريدة وكل إطار مرجعي موجود، وإطار الزمن يتبع نمط الحلقة بالضبط فloop يلفّ عند مدة المقطع وonce يثبّت على الإطار الأخير وpingpong يعكس دون تكرار إطاري الطرفين، والمواضع تُركَّب على المسرح بz صاعد وألفا لكل بكسل فوق الخلفية المعلنة والمواضع الأعلى تكسب التداخلات، والتغطية والتداخل والإطارات المميزة المعروضة والمعتمات لكل عينة مقاسة من التركيب الحقيقي لا معلنة، والحدود المعلنة مقاسة والمقاطع عند أرضيتها أو فوقها والتغطية عند أرضيتها أو فوقها والتداخل عند سقفه أو تحته، وتركيب الورقة نفسها مرتين يعطي مشهدًا وورقة ومواصفة مطابقة بايتًا، وعقد MIT ولا كود ولا رسم مدمج أو منسوخ، والتقطيع والتوقيت والتركيب والفحوص محليًا وبلا حساب ولا قياس عن بُعد ولا مولّد مستضاف، والمشهد والورقة والمواصفة تُشحن حرفيًا مبصومة والبصمات تعاد من البايتات الحقيقية وبيان وتصدير JSON وCSV قبل الشحن (sheetstage spritesheet clip metadata trigger state direction loop once pingpong stage composite preview coverage overlap)',
        'board{name}, licence, title, stem, sheet, palette, frames, clips, stage, placements, sample_times, constraints, renderer, sheetstage_licence, account, telemetry, api_key, remote_asset, measures, outputs, compile_hash, rendered? | title+frames, accepted?'),
}


def _walker_frame(leg_phase, arm_phase, bob):
    # ماشٍ صغير 8x10: رأس وجذع وذراعان وساقان متأرجحة.
    rows = [["."] * 8 for _ in range(10)]
    top = 1 + bob
    for x in (3, 4):
        rows[top][x] = rows[top + 1][x] = "H"
        for y in range(top + 2, top + 5):
            rows[y][x] = "B"
    rows[top + 2][2 if arm_phase else 5] = "B"
    rows[top + 3][5 if arm_phase else 2] = "B"
    legs = ((2, 5), (3, 4), (5, 2), (3, 4))[leg_phase % 4]
    for y in (top + 5, top + 6):
        rows[y][legs[0]] = rows[y][legs[1]] = "L"
    return ["".join(row) for row in rows]


def sheetstage_demo_bundle():
    frames = [_walker_frame(i, i % 2, i % 2) for i in range(4)]
    frames += [_walker_frame(1, 0, 0), _walker_frame(1, 1, 0),
               _walker_frame(3, 0, 1), _walker_frame(3, 1, 1)]
    bundle = {
        "board": {"name": "sheetstage-walker-demo"},
        "licence": "contract-only",
        "title": "sheetstage-walker-demo",
        "stem": "sheetstage/walker",
        "sheet": {"cols": 4, "rows": 2,
                  "cell_w": 8, "cell_h": 10},
        "palette": {"H": [240, 200, 160, 255],
                    "B": [120, 40, 60, 255],
                    "L": [60, 60, 90, 255]},
        "frames": frames,
        "clips": [
            {"role": "hero", "name": "walk",
             "trigger": "move", "state": "grounded",
             "direction": "right", "loop": "loop", "fps": 8,
             "frames": [0, 1, 2, 3],
             "tags": ["locomotion", "side"]},
            {"role": "hero", "name": "idle",
             "trigger": "none", "state": "grounded",
             "direction": "none", "loop": "pingpong",
             "fps": 4, "frames": [4, 5, 6, 7],
             "tags": ["idle"]},
            {"role": "hero", "name": "land",
             "trigger": "touchdown", "state": "landing",
             "direction": "down", "loop": "once", "fps": 12,
             "frames": [6, 7, 4],
             "tags": ["landing", "one-shot"]}],
        "stage": {"w": 36, "h": 16, "scale": 6,
                  "bg": [24, 28, 40, 255]},
        "placements": [
            {"clip": "idle", "x": 2, "y": 4, "z": 1,
             "at_s": 0},
            {"clip": "walk", "x": 14, "y": 4, "z": 2,
             "at_s": 0},
            {"clip": "land", "x": 26, "y": 4, "z": 3,
             "at_s": 0.25}],
        "sample_times": [0, 0.25, 0.5, 0.75, 1.0, 1.5],
        "constraints": {"min_clips": 3,
                        "min_coverage_pct": 5,
                        "max_overlap_pct": 10},
        "renderer": "sheetstage-local",
        "sheetstage_licence": {"code": "MIT",
                               "assets_bundled": False},
        "account": None, "telemetry": None,
        "api_key": None, "remote_asset": None}
    bundle["measures"] = sheetstage_measure(bundle)
    bundle["outputs"] = sheetstage_outputs(bundle)
    compiled = _sheetstage_compile_bundle(bundle)
    bundle["compile_hash"] = compiled["compile_hash"]
    bundle["rendered"] = compiled
    return bundle
