"""
بوابة مقبض دوران وتشويه شبكي ثنائي الأبعاد ونصف
(film.turnwarp).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``turnwarp`` في القلم الحي: أفكار سير عمل
مدروسة 2026-12-13 من jaisurya-dev-art/rigby2d
(Apache-2.0 كما دوّنها القلم من قائمة الويب —
محرّر هيكلي ثنائي الأبعاد مشوّهات الدوران والتشويه
فيه 2.5D تتيح لمقبض واحد أن يدير الرأس ويميله في
العمق بينما شبكات متداخلة تحني أي شبكة؛ المحرّر
ومشغّلاته وخادم MCP تبقى خارجًا، عقد فقط). لا كود
ولا مواصفة ولا رسم منسوخ عدا بيانات الإثبات
الاصطناعية نفسها التي هي العقد. البوابة تشوّه
فعلًا رسمًا معلنًا: حقل إزاحة شبكي حر ثنائي
الخطية، ثم دوران يضغط أفقيًا بجيب تمام الزاوية
ويزيح كل خلية بعمقها المعلن (parallax)، ثم قص
ميل؛ كل وضعية ترسّم ببقع مرتبة بالعمق وتُقاس
بكسلًا ببكسل. الهوية (دوران=ميل=حني=0) يجب أن
تعيد المصدر حرفيًا. حقل رخصة الكود في حزمة القلم
(``licence`` قاموس) يُحمل هنا باسم
``turnwarp_licence`` لأن ``licence`` في نمط الوردة
هو عقد النقل نفسه؛ تصدير JSON بصيغة حزمة القلم
يعيد التسمية، ولا تتغير أي بصمة إثبات.

الفرق عن القدرات القريبة (تحقّق من
capabilities.json: لا مكافئ مسجّل):
``film.turntable`` يدير مجسّمًا ثلاثي الأبعاد،
و``film.partpose`` و``film.glyphflip`` وضعيات
أجزاء وحروف؛ turnwarp تدير رسمًا مسطحًا واحدًا في
العمق بمقبض واحد وشبكة حني وتقيس كل وضعية.

- :func:`turnwarp_point` موضع خلية مشوّه.
- :func:`turnwarp_pose_pixels` بكسلات وضعية واحدة.
- :func:`turnwarp_sheet_pixels` بكسلات ورقة الوضعيات.
- :func:`turnwarp_depth_pixels` بكسلات خريطة العمق.
- :func:`turnwarp_sheet_bytes` ورقة PNG الحقيقية.
- :func:`turnwarp_depth_bytes` عمق PNG الحقيقي.
- :func:`turnwarp_spec_text` مواصفة JSON القانونية.
- :func:`turnwarp_measure` قياسات الوضعيات المشوّهة.
- :func:`turnwarp_outputs` المخرجات وبصماتها.
- :func:`turnwarp_compile` تجميع العقد وحكمه.
- :func:`turnwarp_manifest_text` بيان العقد.
- :func:`turnwarp_export_json_text` تصدير JSON.
- :func:`turnwarp_export_csv_text` تصدير CSV.
- :func:`turnwarp_demo_bundle` حزمة العرض الواقعية.
البوابة ``turnwarp_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, stem, art,
depth, palette, lattice, poses, scale, bg,
constraints, renderer, turnwarp_licence, account,
telemetry, api_key, remote_asset, measures, outputs,
compile_hash, rendered, status, accepted} بإحدى
عشرة ضمانة. الإعفاءات بكود دقيق + سبب. الفحص مربوط
بمصنع ``gate_check_fn`` المشترك، ومساعد البصمة
مربوط بالمشترك. تحذير واحد خاص بالوردة: سقف
إزاحة معلن أكبر من مرتين ونصف الإزاحة المقاسة
فعلًا يترك تشويهًا مسموحًا بلا حاجة فتحذّر (القلم
لا تحذير عنده وسقف عرضه 600 مقابل 277 مقاسة يبقى
تحت العتبة؛ موثّق، ولا يغيّر حقائق الإثبات
الجيدة/السيئة). فحص الميل هنا صريح (وضعية ميل
غير صفرية تقصّ فعلًا) حيث اكتفى القلم بقياسه ضمن
الوضعيات؛ موثّق أيضًا.

حد صريح: مضيف jaisurya-dev-art/rigby2d
(Apache-2.0 كما دوّنها القلم، عقد فقط) ومحرّره
ومشغّلاته وعيناته ورسمه تبقى خارجًا؛ البوابة
تشوّه وترسّم وتحكم هنا محليًا فقط، ولا يُدّعى أن
المضيف شُغّل.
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

CAPABILITY = "film.turnwarp"

TURNWARP_GUARANTEES = (
    ("lattice", "the free-form lattice offsets are bilinearly "
     "interpolated over the art and scaled by the pose bend; "
     "bend 0 leaves every cell where it was"),
    ("turn", "one turn handle squeezes x by cos(turn*angle) "
     "about the centre and parallaxes each cell by "
     "turn*depth, so near features travel further "
     "than far ones"),
    ("tilt", "tilt shears y by x-offset and depth, and "
     "foreshortens y by cos(tilt*angle)"),
    ("identity", "turn=tilt=bend=0 reproduces the source art "
     "cell for cell; a neutral pose is never a redraw"),
    ("monotonic", "depth-weighted centroid x rises strictly "
     "as turn goes -0.8 -> 0 -> +0.8, measured on real "
     "probe renders"),
    ("measure", "opaque cells, bbox, centroid shift and "
     "per-cell displacement are measured from the real "
     "warped poses, not declared"),
    ("limits", "declared limits are measured: poses at or "
     "above their floor, worst pose keeps at least its "
     "opaque-ratio floor, displacement at or under its "
     "ceiling"),
    ("deterministic", "warping the same bundle twice gives "
     "byte-identical sheet, depth and spec outputs"),
    ("licence", "contract Apache-2.0; no code or art bundled "
     "or copied"),
    ("local", "warping and checks run locally; no account, "
     "telemetry or hosted editor"),
    ("ship", "sheet, depth and spec shipped verbatim and "
     "hashed; hashes recompute from the real bytes"))
TURNWARP_STATUSES = ("completed", "failed")
TURNWARP_LOCAL = ("local", "mock", "living-pen",
                  "turnwarp-local", "browser-local")

_turnwarp_hash = _gate_hash

# زوايا المقبض ومعامل إزاحة العمق (عقد الإثبات).
_TURN_ANGLE = 1.05
_TILT_ANGLE = 0.6
_PARALLAX = 0.22


def _colour(value, what):
    if (not isinstance(value, (list, tuple)) or len(value) != 4
            or any(isinstance(c, bool) or not isinstance(c, int)
                   or c < 0 or c > 255 for c in value)):
        raise ValueError("%s %r; RGBA ints 0-255 only"
                         % (what, value))
    return tuple(value)


def _num(value, what, lo, hi):
    if (isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not lo <= value <= hi):
        raise ValueError("%s %r; number %s-%s only"
                         % (what, value, lo, hi))
    return float(value)


def _spec(bundle):
    art = bundle.get("art") or []
    if not art or any(not isinstance(r, str) for r in art):
        raise ValueError("art must be rows of palette chars")
    h, w = len(art), len(art[0])
    if not (4 <= w <= 64 and 4 <= h <= 64) \
            or any(len(r) != w for r in art):
        raise ValueError("art must be a rectangle 4-64 a side")
    palette = {}
    for key, value in (bundle.get("palette") or {}).items():
        if not isinstance(key, str) or len(key) != 1 \
                or key == ".":
            raise ValueError("palette key %r; one char, "
                             "not '.'" % (key,))
        palette[key] = _colour(value, "palette[%s]" % key)
    if not palette:
        raise ValueError("palette must declare colours")
    for row in art:
        for ch in row:
            if ch != "." and ch not in palette:
                raise ValueError("art char %r not in palette"
                                 % ch)
    if not any(ch != "." for row in art for ch in row):
        raise ValueError("art is fully empty")
    depth = bundle.get("depth") or []
    if len(depth) != h or any(
            not isinstance(r, str) or len(r) != w
            or any(not c.isdigit() for c in r) for r in depth):
        raise ValueError("depth must be digit rows matching "
                         "the art size")
    for y in range(h):
        for x in range(w):
            if art[y][x] == "." and depth[y][x] != "0":
                raise ValueError("empty cell (%d,%d) has "
                                 "depth %s" % (x, y,
                                               depth[y][x]))
    lattice = bundle.get("lattice") or {}
    cols, rows = lattice.get("cols"), lattice.get("rows")
    for name, v in (("cols", cols), ("rows", rows)):
        if isinstance(v, bool) or not isinstance(v, int) \
                or not 2 <= v <= 8:
            raise ValueError("lattice.%s %r; int 2-8 only"
                             % (name, v))
    offsets = lattice.get("offsets") or []
    if len(offsets) != cols * rows:
        raise ValueError("lattice offsets %d; grid %dx%d "
                         "needs %d" % (len(offsets), cols,
                                       rows, cols * rows))
    parsed_offsets = []
    for i, off in enumerate(offsets):
        if not isinstance(off, (list, tuple)) or len(off) != 2:
            raise ValueError("lattice offset %d must be "
                             "[dx, dy]" % i)
        parsed_offsets.append((
            _num(off[0], "offset dx", -4, 4),
            _num(off[1], "offset dy", -4, 4)))
    if not any(dx or dy for dx, dy in parsed_offsets):
        raise ValueError("lattice offsets are all zero; "
                         "nothing would bend")
    poses = bundle.get("poses") or []
    if not poses:
        raise ValueError("at least one pose required")
    seen, parsed_poses = set(), []
    for pose in poses:
        name = pose.get("name")
        if not str(name or "").strip() or name in seen:
            raise ValueError("pose name %r missing/duplicated"
                             % (name,))
        seen.add(name)
        parsed_poses.append({
            "name": name,
            "turn": _num(pose.get("turn"), "pose turn",
                         -1, 1),
            "tilt": _num(pose.get("tilt"), "pose tilt",
                         -1, 1),
            "bend": _num(pose.get("bend"), "pose bend",
                         0, 1)})
    scale = bundle.get("scale")
    if isinstance(scale, bool) or not isinstance(scale, int) \
            or not 1 <= scale <= 16:
        raise ValueError("scale %r; int 1-16 only" % (scale,))
    return {"w": w, "h": h, "art": list(art),
            "palette": palette,
            "depth": [[int(c) for c in r] for r in depth],
            "cols": cols, "rows": rows,
            "offsets": parsed_offsets, "poses": parsed_poses,
            "scale": scale,
            "bg": _colour(bundle.get("bg"), "bg")}


def _lattice_offset(spec, x, y):
    """إزاحة الشبكة عند خلية، استيفاء ثنائي الخطية."""
    cols, rows, offsets = spec["cols"], spec["rows"], \
        spec["offsets"]
    u = x / (spec["w"] - 1) * (cols - 1)
    v = y / (spec["h"] - 1) * (rows - 1)
    x0 = min(int(math.floor(u)), cols - 2)
    y0 = min(int(math.floor(v)), rows - 2)
    fu, fv = u - x0, v - y0
    total = [0.0, 0.0]
    for j, wy in ((y0, 1 - fv), (y0 + 1, fv)):
        for i, wx in ((x0, 1 - fu), (x0 + 1, fu)):
            dx, dy = offsets[j * cols + i]
            total[0] += dx * wx * wy
            total[1] += dy * wx * wy
    return total


def _point(spec, x, y, depth, pose):
    """حني الشبكة ثم ضغط الدوران وإزاحة العمق ثم قص الميل."""
    dx, dy = _lattice_offset(spec, x, y)
    bend = pose.get("bend", 0)
    x1, y1 = x + dx * bend, y + dy * bend
    cx, cy = (spec["w"] - 1) / 2.0, (spec["h"] - 1) / 2.0
    turn, tilt = pose.get("turn", 0), pose.get("tilt", 0)
    x2 = (cx + (x1 - cx) * math.cos(turn * _TURN_ANGLE)
          + turn * depth * _PARALLAX)
    y2 = (cy + (y1 - cy) * math.cos(tilt * _TILT_ANGLE)
          + tilt * (x1 - cx) * 0.18
          + tilt * depth * 0.08)
    return x2, y2


def turnwarp_point(bundle, x, y, depth, pose):
    """الموضع المشوّه العائم لخلية واحدة تحت وضعية."""
    return _point(_spec(bundle), x, y, depth, pose)


def _pose_cells(spec, pose):
    """خلايا الوجهة {(x,y): (عمق، لون)} بعد التشويه؛
    الأعمق يفوز عند التزاحم على خلية واحدة."""
    cells = {}
    for y in range(spec["h"]):
        for x in range(spec["w"]):
            ch = spec["art"][y][x]
            if ch == ".":
                continue
            d = spec["depth"][y][x]
            fx, fy = _point(spec, x, y, d, pose)
            dx, dy = int(round(fx)), int(round(fy))
            if not (0 <= dx < spec["w"]
                    and 0 <= dy < spec["h"]):
                continue
            old = cells.get((dx, dy))
            if old is None or d >= old[0]:
                cells[(dx, dy)] = (d, spec["palette"][ch])
    return cells


def _cells_pixels(spec, cells):
    scale, bg = spec["scale"], spec["bg"]
    pixels = [[bg] * (spec["w"] * scale)
              for _ in range(spec["h"] * scale)]
    for (x, y), (_d, colour) in sorted(
            cells.items(), key=lambda kv: kv[1][0]):
        a = colour[3] / 255.0
        for py in range(y * scale, (y + 1) * scale):
            for px in range(x * scale, (x + 1) * scale):
                dst = pixels[py][px]
                pixels[py][px] = tuple(
                    int(round(colour[i] * a
                              + dst[i] * (1 - a)))
                    for i in range(3)) + (255,)
    return pixels


def turnwarp_pose_pixels(bundle, pose_name):
    """بكسلات وضعية مسماة واحدة فوق الخلفية."""
    spec = _spec(bundle)
    for pose in spec["poses"]:
        if pose["name"] == pose_name:
            return _cells_pixels(spec,
                                 _pose_cells(spec, pose))
    raise ValueError("pose %r unknown" % (pose_name,))


def turnwarp_sheet_pixels(bundle):
    """ورقة الوضعيات كلها جنبًا إلى جنب بفجوة مقياس."""
    spec = _spec(bundle)
    w, h, scale, bg = spec["w"], spec["h"], \
        spec["scale"], spec["bg"]
    poses = spec["poses"]
    width = len(poses) * w * scale + (len(poses) - 1) * scale
    pixels = [[bg] * width for _ in range(h * scale)]
    for i, pose in enumerate(poses):
        tile = _cells_pixels(spec, _pose_cells(spec, pose))
        ox = i * (w * scale + scale)
        for y in range(h * scale):
            pixels[y][ox:ox + w * scale] = tile[y]
    return pixels


def turnwarp_depth_pixels(bundle):
    """خريطة العمق رمادية: العمق 0-9 إلى 0-255."""
    spec = _spec(bundle)
    scale = spec["scale"]
    pixels = [[(0, 0, 0, 255)] * (spec["w"] * scale)
              for _ in range(spec["h"] * scale)]
    for y in range(spec["h"]):
        for x in range(spec["w"]):
            if spec["art"][y][x] == ".":
                continue
            v = int(round(spec["depth"][y][x] / 9 * 255))
            for py in range(y * scale, (y + 1) * scale):
                for px in range(x * scale, (x + 1) * scale):
                    pixels[py][px] = (v, v, v, 255)
    return pixels


def _png(pixels):
    from PIL import Image
    img = Image.new("RGBA", (len(pixels[0]), len(pixels)))
    img.putdata([px for row in pixels for px in row])
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def turnwarp_sheet_bytes(bundle):
    """ورقة PNG الحقيقية."""
    return _png(turnwarp_sheet_pixels(bundle))


def turnwarp_depth_bytes(bundle):
    """عمق PNG الحقيقي."""
    return _png(turnwarp_depth_pixels(bundle))


def turnwarp_spec_text(bundle):
    """مواصفة JSON القانونية: رسم وعمق وشبكة ووضعيات."""
    body = {key: bundle.get(key) for key in (
        "title", "art", "depth", "palette", "lattice",
        "poses", "scale", "bg", "constraints")}
    return json.dumps(body, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def _centroid(cells):
    total = sum(d + 1 for d, _c in cells.values())
    cx = sum(x * (d + 1) for (x, _y), (d, _c)
             in cells.items()) / total
    cy = sum(y * (d + 1) for (_x, y), (d, _c)
             in cells.items()) / total
    return cx, cy


def turnwarp_measure(bundle):
    """قياسات معادة من الوضعيات المشوّهة فعلًا: خلايا
    معتمة وصندوق محيط وإزاحة مركز ثقل وإزاحة كل خلية
    وهوية محايدة ورتابة مركز الثقل مع الدوران وأثر
    الحني الكامل."""
    spec = _spec(bundle)
    w, h, art, depth = spec["w"], spec["h"], \
        spec["art"], spec["depth"]
    poses, scale = spec["poses"], spec["scale"]
    src = {(x, y) for y in range(h) for x in range(w)
           if art[y][x] != "."}
    neutral = {"name": "_neutral", "turn": 0.0, "tilt": 0.0,
               "bend": 0.0}
    neutral_cells = _pose_cells(spec, neutral)
    identity_diff = len(set(neutral_cells) ^ src)
    probes = [_pose_cells(spec, {"name": "_p", "turn": t,
                                 "tilt": 0.0, "bend": 0.0})
              for t in (-0.8, 0.0, 0.8)]
    probe_cx = [_centroid(c)[0] for c in probes]
    monotonic = int(probe_cx[0] < probe_cx[1] < probe_cx[2])
    bent = _pose_cells(spec, {"name": "_b", "turn": 0.0,
                              "tilt": 0.0, "bend": 1.0})
    lattice_effect = len(set(bent) ^ src)
    base_cx, _base_cy = _centroid(neutral_cells)
    opaque, widths, heights = [], [], []
    shift_max, disp = 0.0, []
    for pose in poses:
        cells = _pose_cells(spec, pose)
        opaque.append(len(cells))
        xs = [x for x, _y in cells]
        ys = [y for _x, y in cells]
        widths.append(max(xs) - min(xs) + 1)
        heights.append(max(ys) - min(ys) + 1)
        shift_max = max(shift_max,
                        abs(_centroid(cells)[0] - base_cx))
        for y in range(h):
            for x in range(w):
                if art[y][x] == ".":
                    continue
                fx, fy = _point(spec, x, y, depth[y][x], pose)
                disp.append(math.hypot(fx - x, fy - y))
    return {
        "w": w, "h": h, "poses": len(poses),
        "lattice_cols": spec["cols"],
        "lattice_rows": spec["rows"],
        "lattice_points": spec["cols"] * spec["rows"],
        "opaque_src": len(src),
        "opaque_min": min(opaque), "opaque_max": max(opaque),
        "opaque_ratio_pct": int(round(
            100 * min(opaque) / len(src))),
        "width_min": min(widths), "width_max": max(widths),
        "height_min": min(heights),
        "height_max": max(heights),
        "centroid_shift_max_x100": int(round(shift_max * 100)),
        "displacement_mean_x100": int(round(
            100 * sum(disp) / len(disp))),
        "displacement_max_x100": int(round(100 * max(disp))),
        "identity_ok": int(identity_diff == 0),
        "identity_diff": identity_diff,
        "monotonic_ok": monotonic,
        "probe_centroid_span_x100": int(round(
            100 * (probe_cx[2] - probe_cx[0]))),
        "lattice_effect_cells": lattice_effect,
        "turn_range_x100": int(round(100 * (
            max(p["turn"] for p in poses)
            - min(p["turn"] for p in poses)))),
        "scale": scale,
        "img_w": len(poses) * w * scale
        + (len(poses) - 1) * scale,
        "img_h": h * scale}


def turnwarp_outputs(bundle):
    """ورقة وعمق ومواصفة، بصمات معادة من البايتات
    والنصوص الحقيقية."""
    stem = bundle.get("stem") or "project"
    return {
        "sheet": {"file": stem + "_sheet.png",
                  "hash": _turnwarp_hash(
                      turnwarp_sheet_bytes(bundle).hex())},
        "depth": {"file": stem + "_depth.png",
                  "hash": _turnwarp_hash(
                      turnwarp_depth_bytes(bundle).hex())},
        "spec": {"file": stem + "_spec.json",
                 "hash": _turnwarp_hash(
                     turnwarp_spec_text(bundle))}}


def turnwarp_compile(title, bundle):
    """تجميع العقد: وضعيات ومعتمة مصدر وهوية ومخرجات."""
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    m = turnwarp_measure(bundle)
    body = {"title": title, "poses": m["poses"],
            "opaque_src": m["opaque_src"],
            "identity_ok": m["identity_ok"],
            "outputs": {k: v["file"] for k, v in
                        turnwarp_outputs(bundle).items()}}
    body["compile_hash"] = _turnwarp_hash(body)
    return body


def _turnwarp_compile_bundle(b):
    return turnwarp_compile(b.get("title"), b)


def turnwarp_manifest_text(bundle):
    """بيان العقد: وضعيات ومعتمة وهوية ومخرجات."""
    compiled = _turnwarp_compile_bundle(bundle)
    outputs = turnwarp_outputs(bundle)
    lines = ["turnwarp %s" % compiled["title"],
             "poses %d opaque_src %d identity_ok %d"
             % (compiled["poses"], compiled["opaque_src"],
                compiled["identity_ok"])]
    for name in sorted(outputs):
        lines.append("%s %s %s" % (name, outputs[name]["file"],
                                   outputs[name]["hash"]))
    lines.append("compile %s" % compiled["compile_hash"])
    return "\n".join(lines) + "\n"


def turnwarp_export_json_text(bundle):
    """تصدير JSON للحزمة كما أُعطيت."""
    return json.dumps(bundle, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def turnwarp_export_csv_text(bundle):
    """تصدير CSV للقياسات المعادة."""
    m = turnwarp_measure(bundle)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["measure", "value"])
    for key in sorted(m):
        writer.writerow([key, m[key]])
    return buf.getvalue()


def _turnwarp_raw_findings(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message,
                         "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("turnwarp-invalid-input", "error",
            "turnwarp bundle must be a dict",
            "declare a turnwarp bundle", "local")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("turnwarp-board-undeclared", "error",
            "turnwarp name not declared",
            "declare board {name}", "local")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("turnwarp-licence", "error",
            "licence %r is not contract-only "
            "(jaisurya-dev-art/rigby2d, Apache-2.0 as Pen "
            "documented 2026-12-13; 2.5D turn/warp "
            "deformers turning a flat drawing in depth; "
            "house pattern contract-only, host editor/"
            "runtimes outside, no code or art copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied",
            "licence")
    try:
        m = turnwarp_measure(d)
    except (ValueError, TypeError, IndexError,
            KeyError) as exc:
        add("turnwarp-lattice", "error",
            "art does not warp: %s" % exc,
            "declare art the lattice can bend", "lattice")
        return findings, isinstance(d.get("rendered"), dict), \
            False, {}
    declared = d.get("measures") or {}
    for key in sorted(m):
        if declared.get(key) != m[key]:
            add("turnwarp-measure", "error",
                "measures declare %s=%r, poses measure %r"
                % (key, declared.get(key), m[key]),
                "ship the recomputed measures", "measure")
    if not m["lattice_effect_cells"]:
        add("turnwarp-lattice", "error",
            "full bend changes no cell; the lattice is "
            "decorative",
            "bend the lattice so cells actually move",
            "lattice")
    if m["width_min"] >= m["width_max"]:
        add("turnwarp-turn", "error",
            "every pose is %d cells wide; the turn never "
            "foreshortens" % m["width_max"],
            "turn far enough to foreshorten the drawing",
            "turn")
    tilts = [p.get("tilt") or 0 for p in d.get("poses") or []
             if isinstance(p, dict)]
    probe = turnwarp_point(
        d, m["w"] - 1, m["h"] // 2, 5,
        {"turn": 0, "tilt": 0.7, "bend": 0})
    still = turnwarp_point(
        d, m["w"] - 1, m["h"] // 2, 5,
        {"turn": 0, "tilt": 0, "bend": 0})
    if not any(tilts) or abs(probe[1] - still[1]) < 0.01:
        add("turnwarp-tilt", "error",
            "no pose tilts, or tilt does not shear y; "
            "the tilt handle is decorative",
            "declare a pose with a real tilt", "tilt")
    if not m["identity_ok"]:
        add("turnwarp-identity", "error",
            "neutral pose differs from source by %d cells"
            % m["identity_diff"],
            "a neutral pose must reproduce the source",
            "identity")
    if not m["monotonic_ok"]:
        add("turnwarp-monotonic", "error",
            "centroid does not rise with turn; the handle "
            "turns the wrong way",
            "parallax near features further than far ones",
            "monotonic")
    limits = d.get("constraints") or {}
    floor = limits.get("min_poses")
    if floor is None or m["poses"] < int(floor):
        add("turnwarp-limits", "error",
            "poses %d, floor %r" % (m["poses"], floor),
            "declare at least the floor of poses", "limits")
    ratio = limits.get("min_opaque_ratio_pct")
    if ratio is None or m["opaque_ratio_pct"] < int(ratio):
        add("turnwarp-limits", "error",
            "worst pose keeps %d%% of cells, floor %r; "
            "the warp eats the drawing"
            % (m["opaque_ratio_pct"], ratio),
            "keep the worst pose above its opaque floor",
            "limits")
    cap = limits.get("max_displacement_x100")
    if cap is None or m["displacement_max_x100"] > int(cap):
        add("turnwarp-limits", "error",
            "displacement max %d, ceiling %r"
            % (m["displacement_max_x100"], cap),
            "keep displacement under its ceiling", "limits")
    elif int(cap) > 2.5 * m["displacement_max_x100"]:
        add("turnwarp-loose-displacement", "warning",
            "displacement ceiling %s allows warping far "
            "beyond the measured %d; a tight ceiling "
            "keeps the drawing intact"
            % (cap, m["displacement_max_x100"]),
            "declare a ceiling near the measured "
            "displacement or accept the slack", "limits")
    try:
        if turnwarp_sheet_bytes(d) != turnwarp_sheet_bytes(d) \
                or turnwarp_depth_bytes(d) \
                != turnwarp_depth_bytes(d) \
                or turnwarp_spec_text(d) \
                != turnwarp_spec_text(d):
            add("turnwarp-deterministic", "error",
                "re-warp differs; same bundle must give "
                "same bytes",
                "make warping deterministic",
                "deterministic")
    except (ValueError, TypeError, IndexError,
            KeyError) as exc:
        add("turnwarp-deterministic", "error",
            "art does not re-warp: %s" % exc,
            "warp the sheet and depth locally",
            "deterministic")
    turnwarp_licence = d.get("turnwarp_licence") or {}
    if turnwarp_licence.get("code") != "Apache-2.0":
        add("turnwarp-licence", "error",
            "turnwarp licence %r; contract is Apache-2.0"
            % (turnwarp_licence,),
            "declare the Apache-2.0 contract", "licence")
    if turnwarp_licence.get("assets_bundled"):
        add("turnwarp-licence", "error",
            "code/art assets bundled; the gate carries "
            "the contract, not the art",
            "bundle no code or art", "licence")
    try:
        outputs = turnwarp_outputs(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("turnwarp-invalid-input", "error", str(exc),
            "declare a bundle outputs can hold", "ship")
        outputs = {}
    declared_out = d.get("outputs") or {}
    for kind in ("sheet", "depth", "spec"):
        got = declared_out.get(kind) or {}
        want = outputs.get(kind) or {}
        if got.get("file") != want.get("file"):
            add("turnwarp-ship", "error",
                "%s output %r, gate writes %r"
                % (kind, got.get("file"), want.get("file")),
                "write sheet, depth and spec", "ship")
        elif got.get("hash") != want.get("hash"):
            add("turnwarp-ship", "error",
                "%s hash does not recompute from the "
                "real bytes" % kind,
                "ship the recomputed output hashes", "ship")
    if d.get("renderer") not in TURNWARP_LOCAL:
        add("turnwarp-local", "error",
            "renderer %r is not local" % d.get("renderer"),
            "warp and rasterise locally", "local")
    for key in ("account", "telemetry", "api_key",
                "remote_asset"):
        if d.get(key):
            add("turnwarp-local", "error",
                "%s %r declared; local means local"
                % (key, d.get(key)),
                "drop account, telemetry and remote assets",
                "local")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        compiled = _turnwarp_compile_bundle(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("turnwarp-invalid-input", "error", str(exc),
            "declare a bundle the compiler can hold", "ship")
        compiled = None
    if compiled is not None:
        facts = {"poses": compiled["poses"],
                 "opaque_src": compiled["opaque_src"],
                 "identity_ok": compiled["identity_ok"],
                 "compile_hash": compiled["compile_hash"],
                 "turnwarp_ready": not any(
                     f["severity"] == "error"
                     for f in findings)}
        if d.get("compile_hash") is not None \
                and compiled["compile_hash"] \
                != d["compile_hash"]:
            add("turnwarp-ship", "error",
                "compile hash does not recompute",
                "ship the recomputed compile", "ship")
            facts["turnwarp_ready"] = False
        if complete:
            if rendered != compiled:
                add("turnwarp-rendered-mismatch", "error",
                    "rendered turnwarp compile differs from "
                    "turnwarp_compile output",
                    "ship turnwarp_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in TURNWARP_STATUSES:
        add("turnwarp-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "ship")
    elif status == "failed":
        add("turnwarp-output-failed", "error",
            "turnwarp marked failed",
            "re-warp the poses; do not ship", "ship")
    return findings, complete, verified, facts


def _turnwarp_evaluate(d):
    raw, complete, verified, facts = \
        _turnwarp_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "turnwarp-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without "
                            "a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "turnwarp-accept-unknown-code",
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


def _turnwarp_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("turnwarp bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "stem", "art",
            "depth", "palette", "lattice", "poses",
            "scale", "bg", "constraints", "renderer",
            "turnwarp_licence", "account", "telemetry",
            "api_key", "remote_asset", "measures",
            "outputs", "compile_hash")}
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def turnwarp_plan(d):
    """تخطّط بوابة turnwarp: board/licence/title/stem/
    art/depth/palette/lattice/poses/scale/bg/
    constraints/renderer/turnwarp_licence +
    rendered/status/accepted. الجاهزية تحتاج صفر
    أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("turnwarp", _turnwarp_normalise,
                      _turnwarp_evaluate, d)


turnwarp_check = _gate_check_fn(
    "turnwarp", "a", _turnwarp_evaluate,
    "turnwarp_coverage",
    doc="تتحقق من قاموس :func:`turnwarp_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


turnwarp_report = _gate_report_fn(
    "turnwarp", turnwarp_check,
    doc="نتيجة البوابة + عدّات لكل كود.")


def turnwarp_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة
    turnwarp الخاصة (الكود ثم الشدة بين قوسين)."""
    result = turnwarp_check(plan)
    lines = ["turnwarp: %d error(s), %d warning(s), "
             "turnwarp_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["turnwarp_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"],
                                     f["severity"],
                                     f["message"]))
    return "\n".join(lines)


def turnwarp_coverage():
    """ضمانات turnwarp الإحدى عشرة، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تعيد الحساب
    بنفسها (إزاحات الشبكة الحرة تُستوفى ثنائي
    الخطية فوق الرسم وتُقاس بحني الوضعية والحني
    صفر يترك كل خلية مكانها، مقبض دوران واحد يضغط
    x بجيب تمام زاوية الدوران حول المركز ويزيح كل
    خلية بعمقها فتسافر الملامح القريبة أبعد من
    البعيدة، الميل يقصّ y بإزاحة x والعمق ويقصّر y
    بجيب تمام زاوية الميل، دوران=ميل=حني=0 يعيد
    الرسم المصدر خلية خلية والوضعية المحايدة ليست
    إعادة رسم أبدًا، مركز الثقل المرجح بالعمق يرتفع
    بصرامة مع الدوران من -0.8 إلى 0 إلى +0.8 مقاسًا
    على تصييرات مجسّ حقيقية، الخلايا المعتمة
    والصندوق المحيط وإزاحة مركز الثقل وإزاحة كل
    خلية تُقاس من الوضعيات المشوّهة الحقيقية لا
    تُعلن، الحدود المعلنة مقاسة والوضعيات عند
    أرضيتها أو فوقها وأسوأ وضعية تحتفظ بأرضية نسبة
    معتمتها والإزاحة عند سقفها أو تحته، تشويه
    الحزمة نفسها مرتين يعطي ورقة وعمقًا ومواصفة
    مطابقة بايتًا، عقد Apache-2.0 ولا كود ولا رسم
    مدمج أو منسوخ، التشويه والفحوص محليًا وبلا حساب
    ولا قياس ولا محرّر مستضاف، الورقة والعمق
    والمواصفة تُشحن حرفيًا مبصومة والبصمات تعاد من
    البايتات الحقيقية)؛ محرّر المضيف ومشغّلاته
    (jaisurya-dev-art/rigby2d، Apache-2.0 كما
    دوّنها القلم، عقد فقط) تبقى خارجًا."""
    return _gate_coverage(TURNWARP_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in TURNWARP_GUARANTEES])


def _handler(payload):
    """حكم film.turnwarp على حزمة معلنة.

    بحمولة فيها title وart بلا rendered يُجمَّع
    العقد هنا أولًا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")؛ حزمة
    داخل مفتاح bundle تُفك أولًا."""
    if not isinstance(payload, dict):
        raise ValueError("turnwarp needs a dict payload")
    bundle = dict(payload.get("bundle") or payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("art") is None:
            raise ValueError(
                "turnwarp needs rendered, or title+art")
        bundle["rendered"] = _turnwarp_compile_bundle(bundle)
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = turnwarp_report(turnwarp_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة مقبض دوران وتشويه شبكي 2.5D: إزاحات الشبكة الحرة تُستوفى ثنائي الخطية فوق الرسم وتُقاس بحني الوضعية والحني صفر يترك كل خلية مكانها، ومقبض دوران واحد يضغط x بجيب تمام زاوية الدوران حول المركز ويزيح كل خلية بعمقها فتسافر الملامح القريبة أبعد من البعيدة، والميل يقصّ y بإزاحة x والعمق ويقصّر y بجيب تمام زاوية الميل، ودوران=ميل=حني=0 يعيد الرسم المصدر خلية خلية والوضعية المحايدة ليست إعادة رسم أبدًا، ومركز الثقل المرجح بالعمق يرتفع بصرامة مع الدوران من -0.8 إلى 0 إلى +0.8 مقاسًا على تصييرات مجسّ حقيقية، والخلايا المعتمة والصندوق المحيط وإزاحة مركز الثقل وإزاحة كل خلية تُقاس من الوضعيات المشوّهة الحقيقية لا تُعلن، والحدود المعلنة مقاسة والوضعيات عند أرضيتها أو فوقها وأسوأ وضعية تحتفظ بأرضية نسبة معتمتها والإزاحة عند سقفها أو تحته، وتشويه الحزمة نفسها مرتين يعطي ورقة وعمقًا ومواصفة مطابقة بايتًا، وعقد Apache-2.0 ولا كود ولا رسم مدمج أو منسوخ، والتشويه والفحوص محليًا وبلا حساب ولا قياس عن بُعد ولا محرّر مستضاف، والورقة والعمق والمواصفة تُشحن حرفيًا مبصومة والبصمات تعاد من البايتات الحقيقية وبيان وتصدير JSON وCSV قبل الشحن (turnwarp turn handle lattice warp deformer depth parallax tilt identity monotonic pose sheet)',
        'board{name}, licence, title, stem, art, depth, palette, lattice, poses, scale, bg, constraints, renderer, turnwarp_licence, account, telemetry, api_key, remote_asset, measures, outputs, compile_hash, rendered? | title+art, accepted?'),
}


def _demo_art():
    # رأس اصطناعي 20x18: وجه وشعر وحاجبان وعينان
    # وأنف عميق وخدان وفم وياقة، بعمق لكل خلية.
    w, h = 20, 18
    art = [["."] * w for _ in range(h)]
    depth = [["0"] * w for _ in range(h)]

    def put(x, y, ch, d):
        if 0 <= x < w and 0 <= y < h:
            art[y][x] = ch
            depth[y][x] = str(d)

    for y in range(h):
        for x in range(w):
            if ((x - 9.5) / 6.5) ** 2 + ((y - 8) / 7) ** 2 <= 1:
                put(x, y, "F", 5)
    for y in range(0, 5):
        for x in range(w):
            if ((x - 9.5) / 7) ** 2 + ((y - 8) / 7.5) ** 2 <= 1 \
                    and y <= 3 + abs(x - 9.5) * 0.25:
                put(x, y, "H", 3)
    for x in (3, 16):
        for y in range(4, 13):
            put(x, y, "H", 3)
    for x in (6, 7, 12, 13):
        put(x, 6, "B", 7)
    for x in (6, 7, 12, 13):
        put(x, 8, "E", 8)
    for y in (9, 10, 11):
        put(9, y, "N", 9)
        put(10, y, "N", 9)
    for x in (5, 14):
        put(x, 11, "C", 6)
    for x in range(7, 13):
        put(x, 13, "M", 7)
    for y in (16, 17):
        for x in range(4, 16):
            put(x, y, "S", 4)
    return (["".join(r) for r in art],
            ["".join(r) for r in depth])


def turnwarp_demo_bundle():
    art, depth = _demo_art()
    bundle = {
        "board": {"name": "turnwarp-head-demo"},
        "licence": "contract-only",
        "title": "turnwarp-head-demo",
        "stem": "turnwarp/head",
        "art": art, "depth": depth,
        "palette": {"F": [240, 200, 160, 255],
                    "H": [90, 55, 35, 255],
                    "B": [60, 40, 30, 255],
                    "E": [30, 30, 40, 255],
                    "N": [220, 170, 130, 255],
                    "C": [235, 150, 140, 255],
                    "M": [160, 60, 70, 255],
                    "S": [120, 40, 60, 255]},
        "lattice": {"cols": 4, "rows": 3, "offsets": [
            [0, 0], [0.6, -0.4], [1.2, -0.4], [1.6, 0],
            [0, 0], [0.4, 0], [0.8, 0], [1.0, 0],
            [0, 0], [0, 0.3], [0.2, 0.3], [0.4, 0]]},
        "poses": [
            {"name": "left", "turn": -0.8, "tilt": 0,
             "bend": 0.3},
            {"name": "front", "turn": 0, "tilt": 0,
             "bend": 0},
            {"name": "right", "turn": 0.8, "tilt": 0,
             "bend": 0.3},
            {"name": "down", "turn": 0.3, "tilt": 0.7,
             "bend": 0.6},
            {"name": "bend", "turn": 0, "tilt": -0.4,
             "bend": 1.0}],
        "scale": 6, "bg": [24, 28, 40, 255],
        "constraints": {"min_poses": 5,
                        "min_opaque_ratio_pct": 55,
                        "max_displacement_x100": 600},
        "renderer": "turnwarp-local",
        "turnwarp_licence": {"code": "Apache-2.0",
                             "assets_bundled": False},
        "account": None, "telemetry": None,
        "api_key": None, "remote_asset": None}
    bundle["measures"] = turnwarp_measure(bundle)
    bundle["outputs"] = turnwarp_outputs(bundle)
    compiled = _turnwarp_compile_bundle(bundle)
    bundle["compile_hash"] = compiled["compile_hash"]
    bundle["rendered"] = compiled
    return bundle
