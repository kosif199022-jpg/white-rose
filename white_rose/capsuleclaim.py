"""
بوابة مطالبة الكبسولات بالبكسلات وتجهيز الوضعيات
تلقائيًا (film.capsuleclaim).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``capsuleclaim`` في القلم الحي: أفكار سير عمل
مدروسة 2026-12-13 من شرح Sprite Studio (MIT كما
دوّنها القلم من الشرح، عقد فقط؛ محرر تجهيز حتمي
نقاطه مسماة — مفصل ومرساة وتماس ومحور — وعظامه
كبسولات تطالب تلقائيًا بكل بكسل معتم داخل أقرب
كبسولة، والبقايا لأقرب عظمة، ودورانات ومقاييس
وإزاحات وحركة جذر وتثبيتات وطبقات z لكل إطار
تتركّب عبر سلاسل الآباء بتعيين أقرب جار فتعطي
المدخلات المتماثلة بايتات PNG متماثلة). لا كود ولا
نص ولا عينة ولا رسم منسوخ عدا بيانات الإثبات
الاصطناعية نفسها التي هي العقد؛ تطبيق سطح المكتب
ومضيفو الذكاء الاصطناعي يبقون خارجًا. البوابة
تُسند فعلًا كل بكسل معتم إلى عظمة بخلوص الكبسولة
المقاس، وتضع البكسلات المُطالب بها عبر سلسلة
الأب، وتصيّر خريطة الملكية وورقة تماس الوضعيات،
وتثبت أن التثبيتات وإعادة التصيير مطابقة بايتًا.
حقل رخصة الكود في حزمة القلم (``licence`` قاموس)
يُحمل هنا باسم ``capsuleclaim_licence`` لأن
``licence`` في نمط الوردة هو عقد النقل نفسه؛
تصدير JSON بصيغة حزمة القلم يعيد التسمية، ولا
تتغير أي بصمة إثبات.

الفرق عن القدرات القريبة (تحقّق من
capabilities.json: لا مكافئ مسجّل):
``film.partpose`` تقص رسمة معتمدة إلى أجزاء على
حوافها وتضعها؛ و``film.layerrig`` تجهّز رسمة
طبقات 2.5D؛ و``film.toonpose`` و``film.rigbridge``
و``film.bonedry`` هياكل ووضعيات عظمية؛
و``film.cosprite`` و``film.sprite_manifest``
و``film.keeplist`` دفاتر سبرايت وحفظ إطارات؛
capsuleclaim وحدها تطالب بكل بكسل معتم لأقرب
كبسولة عظمية بخلوص مقاس ثم تضع المُطالب به عبر
سلسلة الآباء.

- :func:`capsuleclaim_assign` إسناد كل بكسل لعظمة.
- :func:`capsuleclaim_counts` عدّ الداخل والبقايا.
- :func:`capsuleclaim_frame_pixels` وضع إطار واحد.
- :func:`capsuleclaim_measure` قياسات المطالبة والوضع.
- :func:`capsuleclaim_project_text` مواصفة JSON القانونية.
- :func:`capsuleclaim_png_bytes` ورقة الوضعيات الحقيقية.
- :func:`capsuleclaim_ownership_bytes` خريطة الملكية.
- :func:`capsuleclaim_assignment_text` جدول الإسناد CSV.
- :func:`capsuleclaim_outputs` المخرجات وبصماتها.
- :func:`capsuleclaim_compile` تجميع العقد وحكمه.
- :func:`capsuleclaim_manifest_text` بيان العقد.
- :func:`capsuleclaim_export_json_text` تصدير JSON.
- :func:`capsuleclaim_export_csv_text` تصدير CSV.
- :func:`capsuleclaim_demo_bundle` حزمة العرض الواقعية.
البوابة ``capsuleclaim_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, stem,
width, height, palette, grid, points, bones, frames,
constraints, renderer, capsuleclaim_licence, account,
telemetry, api_key, remote_asset, measures, outputs,
compile_hash, rendered, status, accepted} بتسع
ضمانات. الإعفاءات بكود دقيق + سبب. الفحص مربوط
بمصنع ``gate_check_fn`` المشترك، ومساعدا العدد
والبصمة مربوطان بالمشترك. تحذير واحد خاص
بالوردة: سقف بقايا معلن أكبر من 250 بالألف يترك
ربع البكسلات بلا كبسولة فتحذّر (القلم لا تحذير
عنده؛ موثّق، ولا يغيّر حقائق الإثبات
الجيدة/السيئة).

حد صريح: مضيف Sprite Studio (MIT كما دوّنها
القلم، عقد فقط) وتطبيقه وعيناته ورسمه تبقى
خارجًا؛ البوابة تطالب وتضع وتحكم هنا محليًا فقط،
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
from .gate_report import \
    gate_num_finite_named as _gate_num_finite_named
from .gate_report import gate_hash as _gate_hash

CAPABILITY = "film.capsuleclaim"

CAPSULECLAIM_GUARANTEES = (
    ("points", "the rig is named points only (joint, anchor, "
     "contact or pivot); every bone joins two declared points "
     "with a positive radius and an integer z; unknown points, "
     "parents or point kinds block"),
    ("claim", "every opaque pixel is claimed exactly once: by "
     "the capsule with the smallest clearance when inside one, "
     "otherwise as a leftover by the nearest bone; ties break "
     "by z then name, so assignment is deterministic and "
     "coverage is total"),
    ("pose", "per-frame bone rotation, scale and offset about "
     "the bone's first point compose through the parent chain "
     "plus root motion; pixels map nearest-neighbour in z "
     "order, collisions and out-of-bounds are measured"),
    ("hold", "a frame declared as a hold of an earlier frame "
     "renders pixel-identical to it"),
    ("limits", "declared limits are measured, not asserted: "
     "leftover share under its ceiling and every bone claiming "
     "at least the declared minimum of pixels"),
    ("deterministic", "assigning and posing the same spec "
     "twice gives byte-identical ownership, sheet, spec and "
     "assignment outputs"),
    ("licence", "contract MIT; no code or art bundled or "
     "copied"),
    ("local", "assignment, posing and checks run locally; no "
     "account, telemetry or hosted generator"),
    ("ship", "ownership, sheet, spec and assignment shipped "
     "verbatim and hashed; hashes recompute from the real "
     "bytes"))
CAPSULECLAIM_STATUSES = ("completed", "failed")
CAPSULECLAIM_LOCAL = ("local", "mock", "living-pen",
                      "capsuleclaim-local", "browser-local")
_POINT_KINDS = ("joint", "anchor", "contact", "pivot")
_OWNER_COLOURS = (
    (230, 90, 70, 255), (70, 160, 230, 255),
    (90, 200, 120, 255), (240, 190, 60, 255),
    (180, 110, 230, 255), (240, 130, 180, 255),
    (90, 210, 210, 255), (250, 150, 80, 255),
    (150, 220, 90, 255), (120, 140, 250, 255))

_capsuleclaim_num = _gate_num_finite_named
_capsuleclaim_hash = _gate_hash


def _spec(bundle):
    """التحقق من المواصفة: شبكة ونقاط وعظام وإطارات."""
    width, height = bundle.get("width"), bundle.get("height")
    if not isinstance(width, int) \
            or isinstance(width, bool) \
            or not isinstance(height, int) \
            or isinstance(height, bool) \
            or width <= 0 or height <= 0:
        raise ValueError("width/height must be positive ints")
    palette = bundle.get("palette") or {}
    grid = bundle.get("grid") or []
    if len(grid) != height \
            or any(len(r) != width for r in grid):
        raise ValueError(
            "grid must be height rows of width cells")
    for row in grid:
        for sym in row:
            if sym != "." and sym not in palette:
                raise ValueError(
                    "grid symbol %r not in palette" % sym)
    points = {}
    for p in bundle.get("points") or []:
        name = p.get("name")
        if not name or name in points:
            raise ValueError(
                "point name %r missing or duplicate" % name)
        if p.get("kind") not in _POINT_KINDS:
            raise ValueError(
                "point %r kind %r; one of %s"
                % (name, p.get("kind"), _POINT_KINDS))
        points[name] = (
            _capsuleclaim_num(p.get("x"), "point x"),
            _capsuleclaim_num(p.get("y"), "point y"))
    if not points:
        raise ValueError("at least one named point required")
    bones, seen = [], set()
    for b in bundle.get("bones") or []:
        name = b.get("name")
        if not name or name in seen:
            raise ValueError(
                "bone name %r missing or duplicate" % name)
        seen.add(name)
        for end in ("a", "b"):
            if b.get(end) not in points:
                raise ValueError(
                    "bone %r end %s %r is not a point"
                    % (name, end, b.get(end)))
        radius = _capsuleclaim_num(
            b.get("radius"), "bone radius")
        if radius <= 0:
            raise ValueError(
                "bone %r radius must be positive" % name)
        if not isinstance(b.get("z"), int) \
                or isinstance(b.get("z"), bool):
            raise ValueError(
                "bone %r z must be an integer" % name)
        bones.append({"name": name, "parent": b.get("parent"),
                      "a": b["a"], "b": b["b"],
                      "radius": radius, "z": b["z"]})
    if not bones:
        raise ValueError("at least one bone required")
    for b in bones:
        if b["parent"] is not None \
                and b["parent"] not in seen:
            raise ValueError("bone %r parent %r unknown"
                             % (b["name"], b["parent"]))
    by_name = {b["name"]: b for b in bones}
    for b in bones:
        chain, cur = set(), b
        while cur["parent"] is not None:
            if cur["name"] in chain:
                raise ValueError(
                    "bone parent cycle at %r" % cur["name"])
            chain.add(cur["name"])
            cur = by_name[cur["parent"]]
    frames = bundle.get("frames") or []
    if not frames:
        raise ValueError("at least one frame required")
    names = set()
    for f in frames:
        if not f.get("name") or f["name"] in names:
            raise ValueError(
                "frame name %r missing or duplicate"
                % f.get("name"))
        if f.get("hold_of") is not None \
                and f["hold_of"] not in names:
            raise ValueError(
                "frame %r holds %r, not an earlier frame"
                % (f["name"], f.get("hold_of")))
        names.add(f["name"])
        for bone_name in (f.get("pose") or {}):
            if bone_name not in seen:
                raise ValueError(
                    "frame %r poses unknown bone %r"
                    % (f["name"], bone_name))
    return width, height, palette, grid, points, bones, frames


def _segment_distance(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    length2 = dx * dx + dy * dy
    if length2 == 0:
        t = 0.0
    else:
        t = max(0.0, min(1.0, ((px - ax) * dx
                               + (py - ay) * dy) / length2))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def capsuleclaim_assign(bundle):
    """إسناد كل بكسل معتم إلى عظمة واحدة بالضبط.

    يعيد {(x, y): {"bone", "inside", "clearance"}}
    والخلوص مسافة القطعة ناقص نصف قطر الكبسولة.
    """
    _w, _h, _pal, grid, points, bones, _f = _spec(bundle)
    assignment = {}
    for y, row in enumerate(grid):
        for x, sym in enumerate(row):
            if sym == ".":
                continue
            px, py = x + 0.5, y + 0.5
            ranked = []
            for bone in bones:
                ax, ay = points[bone["a"]]
                bx, by = points[bone["b"]]
                clearance = _segment_distance(
                    px, py, ax, ay, bx, by) - bone["radius"]
                ranked.append(
                    (clearance, bone["z"], bone["name"]))
            inside = [r for r in ranked if r[0] <= 0]
            pool = inside if inside else ranked
            clearance, _z, name = min(pool)
            assignment[(x, y)] = {
                "bone": name, "inside": bool(inside),
                "clearance": round(clearance, 6)}
    if not assignment:
        raise ValueError("grid has no opaque pixels to claim")
    return assignment


def capsuleclaim_counts(bundle):
    """عدّ الداخل والبقايا لكل عظمة معلنة."""
    assignment = capsuleclaim_assign(bundle)
    counts = {}
    for cell in assignment.values():
        row = counts.setdefault(cell["bone"],
                                {"inside": 0, "leftover": 0})
        row["inside" if cell["inside"] else "leftover"] += 1
    for bone in bundle.get("bones") or []:
        counts.setdefault(bone["name"],
                          {"inside": 0, "leftover": 0})
    return counts


def _bone_transform(points, bones, frame, bone_name):
    """تحويل أفيني لعظمة في إطار عبر سلسلة الآباء."""
    by_name = {b["name"]: b for b in bones}
    pose = frame.get("pose") or {}

    def local(name):
        bone = by_name[name]
        p = pose.get(name) or {}
        deg = _capsuleclaim_num(p.get("deg", 0), "pose deg")
        scale = _capsuleclaim_num(
            p.get("scale", 1), "pose scale")
        if scale <= 0:
            raise ValueError("pose scale must be positive")
        dx = _capsuleclaim_num(p.get("dx", 0), "pose dx")
        dy = _capsuleclaim_num(p.get("dy", 0), "pose dy")
        rad = math.radians(deg)
        cos = math.cos(rad) * scale
        sin = math.sin(rad) * scale
        ax, ay = points[bone["a"]]
        return (cos, -sin, sin, cos,
                ax + dx - (cos * ax - sin * ay),
                ay + dy - (sin * ax + cos * ay))

    def compose(outer, inner):
        a1, b1, c1, d1, e1, f1 = outer
        a2, b2, c2, d2, e2, f2 = inner
        return (a1 * a2 + b1 * c2, a1 * b2 + b1 * d2,
                c1 * a2 + d1 * c2, c1 * b2 + d1 * d2,
                a1 * e2 + b1 * f2 + e1,
                c1 * e2 + d1 * f2 + f1)

    chain, cur = [], by_name[bone_name]
    while cur is not None:
        chain.append(cur["name"])
        cur = by_name.get(cur["parent"]) \
            if cur["parent"] else None
    transform = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)
    for name in chain:
        transform = compose(local(name), transform)
    root = frame.get("root") or [0, 0]
    if len(root) != 2:
        raise ValueError("frame root must be [dx, dy]")
    rx = _capsuleclaim_num(root[0], "root dx")
    ry = _capsuleclaim_num(root[1], "root dy")
    return compose((1.0, 0.0, 0.0, 1.0, rx, ry), transform)


def capsuleclaim_frame_pixels(bundle, frame):
    """وضع إطار واحد؛ يعيد (بكسلات، تصادمات، خارج)."""
    width, height, palette, grid, points, bones, _f = \
        _spec(bundle)
    if isinstance(frame, str):
        match = [f for f in bundle["frames"]
                 if f["name"] == frame]
        if not match:
            raise ValueError("frame %r unknown" % frame)
        frame = match[0]
    assignment = capsuleclaim_assign(bundle)
    z_of = {b["name"]: b["z"] for b in bones}
    transforms = {b["name"]: _bone_transform(
        points, bones, frame, b["name"]) for b in bones}
    pixels = [[(0, 0, 0, 0)] * width for _ in range(height)]
    written, collisions, oob = {}, 0, 0
    ordered = sorted(assignment.items(),
                     key=lambda kv: (z_of[kv[1]["bone"]],
                                     kv[1]["bone"], kv[0]))
    for (x, y), cell in ordered:
        a, b, c, d, e, f = transforms[cell["bone"]]
        px, py = x + 0.5, y + 0.5
        nx = math.floor(a * px + b * py + e)
        ny = math.floor(c * px + d * py + f)
        if not (0 <= nx < width and 0 <= ny < height):
            oob += 1
            continue
        if (nx, ny) in written:
            collisions += 1
        written[(nx, ny)] = cell["bone"]
        pixels[ny][nx] = tuple(
            int(v) for v in palette[grid[y][x]])
    return pixels, collisions, oob


def _png(pixels):
    from PIL import Image
    height = len(pixels)
    width = len(pixels[0]) if height else 0
    img = Image.new("RGBA", (width, height))
    img.putdata([px for row in pixels for px in row])
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def capsuleclaim_ownership_pixels(bundle):
    """خريطة ملكية: لون ثابت لكل عظمة بترتيب z."""
    width, height, _pal, _g, _pts, bones, _f = _spec(bundle)
    assignment = capsuleclaim_assign(bundle)
    colour = {b["name"]: _OWNER_COLOURS[
                  i % len(_OWNER_COLOURS)]
              for i, b in enumerate(sorted(
                  bones, key=lambda b: (b["z"], b["name"])))}
    pixels = [[(0, 0, 0, 0)] * width for _ in range(height)]
    for (x, y), cell in assignment.items():
        pixels[y][x] = colour[cell["bone"]]
    return pixels


def capsuleclaim_sheet_pixels(bundle):
    """ورقة تماس: كل إطار موضوع جنبًا إلى جنب."""
    width, height, _pal, _g, _pts, _b, frames = \
        _spec(bundle)
    gap = 2
    sheet_w = width * len(frames) + gap * (len(frames) - 1)
    bg = (24, 28, 38, 255)
    sheet = [[bg] * sheet_w for _ in range(height)]
    for i, frame in enumerate(frames):
        pixels, _c, _o = capsuleclaim_frame_pixels(
            bundle, frame)
        ox = i * (width + gap)
        for y in range(height):
            for x in range(width):
                if pixels[y][x][3]:
                    sheet[y][ox + x] = pixels[y][x]
    return sheet


def capsuleclaim_ownership_bytes(bundle):
    """بايتات PNG لخريطة الملكية الحقيقية."""
    return _png(capsuleclaim_ownership_pixels(bundle))


def capsuleclaim_sheet_bytes(bundle):
    """بايتات PNG لورقة الوضعيات الحقيقية."""
    return _png(capsuleclaim_sheet_pixels(bundle))


def capsuleclaim_png_bytes(bundle):
    """ورقة الوضعيات PNG (اسم نمط الوردة)."""
    return capsuleclaim_sheet_bytes(bundle)


def capsuleclaim_spec_text(bundle):
    """مواصفة JSON القانونية: نقاط وعظام وإطارات."""
    body = {key: bundle.get(key) for key in (
        "title", "width", "height", "palette", "grid",
        "points", "bones", "frames", "constraints")}
    return json.dumps(body, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def capsuleclaim_project_text(bundle):
    """مشروع JSON القانوني (اسم نمط الوردة)."""
    return capsuleclaim_spec_text(bundle)


def capsuleclaim_assignment_text(bundle):
    """جدول إسناد CSV: داخل وبقايا ومجموع لكل عظمة."""
    counts = capsuleclaim_counts(bundle)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["bone", "inside", "leftover", "total"])
    for name in sorted(counts):
        row = counts[name]
        writer.writerow([name, row["inside"], row["leftover"],
                         row["inside"] + row["leftover"]])
    return buf.getvalue()


def capsuleclaim_measure(bundle):
    """قياسات المطالبة والوضع المعادة من الإسناد نفسه."""
    width, height, _pal, _g, points, bones, frames = \
        _spec(bundle)
    assignment = capsuleclaim_assign(bundle)
    counts = capsuleclaim_counts(bundle)
    opaque = len(assignment)
    inside = sum(1 for c in assignment.values() if c["inside"])
    leftover = opaque - inside
    frame_pixels, collisions, oob = {}, 0, 0
    for frame in frames:
        pixels, c, o = capsuleclaim_frame_pixels(bundle, frame)
        frame_pixels[frame["name"]] = pixels
        collisions += c
        oob += o
    hold_exact = True
    for frame in frames:
        if frame.get("hold_of"):
            hold_exact = hold_exact and (
                frame_pixels[frame["name"]]
                == frame_pixels[frame["hold_of"]])
    first = frame_pixels[frames[0]["name"]]
    last = frame_pixels[frames[-1]["name"]]
    posed_changed = sum(
        1 for y in range(height) for x in range(width)
        if first[y][x] != last[y][x])
    sheet = capsuleclaim_sheet_pixels(bundle)
    return {
        "width": width, "height": height, "opaque": opaque,
        "points": len(points), "bones": len(bones),
        "frames": len(frames), "inside": inside,
        "leftover": leftover,
        "leftover_permille": leftover * 1000 // opaque,
        "min_bone_pixels": min(
            r["inside"] + r["leftover"]
            for r in counts.values()),
        "coverage_exact": sum(
            r["inside"] + r["leftover"]
            for r in counts.values()) == opaque,
        "hold_exact": bool(hold_exact),
        "posed_changed": posed_changed,
        "collisions": collisions, "out_of_bounds": oob,
        "sheet_w": len(sheet[0]), "sheet_h": len(sheet)}


def capsuleclaim_outputs(bundle):
    """ملكية + ورقة + مواصفة + إسناد، بصمات معادة
    من البايتات والنص الحقيقيين."""
    stem = bundle.get("stem") or "project"
    return {
        "ownership": {
            "file": stem + "_ownership.png",
            "hash": _capsuleclaim_hash(
                capsuleclaim_ownership_bytes(bundle).hex())},
        "sheet": {
            "file": stem + "_sheet.png",
            "hash": _capsuleclaim_hash(
                capsuleclaim_sheet_bytes(bundle).hex())},
        "spec": {
            "file": stem + "_spec.json",
            "hash": _capsuleclaim_hash(
                capsuleclaim_spec_text(bundle))},
        "assignment": {
            "file": stem + "_assignment.csv",
            "hash": _capsuleclaim_hash(
                capsuleclaim_assignment_text(bundle))}}


def capsuleclaim_compile(title, bundle):
    """تجميع العقد: معتم وعظام وإطارات وبقايا ومخرجات."""
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    m = capsuleclaim_measure(bundle)
    body = {"title": title, "opaque": m["opaque"],
            "bones": m["bones"], "frames": m["frames"],
            "leftover": m["leftover"],
            "outputs": {k: v["file"] for k, v in
                        capsuleclaim_outputs(bundle).items()}}
    body["compile_hash"] = _capsuleclaim_hash(body)
    return body


def _capsuleclaim_compile_bundle(b):
    return capsuleclaim_compile(b.get("title"), b)


def capsuleclaim_manifest_text(bundle):
    """بيان العقد: عدّات ومخرجات وبصمة التجميع."""
    compiled = _capsuleclaim_compile_bundle(bundle)
    outputs = capsuleclaim_outputs(bundle)
    lines = ["capsuleclaim %s" % compiled["title"],
             "opaque %d bones %d frames %d leftover %d"
             % (compiled["opaque"], compiled["bones"],
                compiled["frames"], compiled["leftover"])]
    for name in sorted(outputs):
        lines.append("%s %s %s" % (name, outputs[name]["file"],
                                   outputs[name]["hash"]))
    lines.append("compile %s" % compiled["compile_hash"])
    return "\n".join(lines) + "\n"


def capsuleclaim_export_json_text(bundle):
    """تصدير JSON القانوني للحزمة كما أُعلنت."""
    return json.dumps(bundle, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def capsuleclaim_export_csv_text(bundle):
    """تصدير CSV لقياسات المطالبة والوضع."""
    m = capsuleclaim_measure(bundle)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["measure", "value"])
    for key in sorted(m):
        writer.writerow([key, m[key]])
    return buf.getvalue()


def _capsuleclaim_raw_findings(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("capsuleclaim-invalid-input", "error",
            "capsuleclaim bundle must be a dict",
            "declare a capsuleclaim bundle", "local")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("capsuleclaim-board-undeclared", "error",
            "capsuleclaim name not declared",
            "declare board {name}", "local")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("capsuleclaim-licence", "error",
            "licence %r is not contract-only "
            "(Sprite Studio, MIT as Pen documented "
            "2026-12-13; named points and capsule bones "
            "auto-claim every opaque pixel; house pattern "
            "contract-only, host app/samples/art outside, "
            "no code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied",
            "licence")
    try:
        m = capsuleclaim_measure(d)
    except (ValueError, TypeError, IndexError,
            KeyError) as exc:
        add("capsuleclaim-points", "error",
            "rig does not assign/pose: %s" % exc,
            "declare named points and capsule bones "
            "that claim the grid", "points")
        return findings, isinstance(d.get("rendered"), dict), \
            False, {}
    declared = d.get("measures") or {}
    for key in sorted(m):
        if declared.get(key) != m[key]:
            add("capsuleclaim-claim", "error",
                "measures declare %s=%r, rig measures %r"
                % (key, declared.get(key), m[key]),
                "ship the recomputed measures", "claim")
    if not m["coverage_exact"]:
        add("capsuleclaim-claim", "error",
            "bone claims do not add up to the opaque "
            "pixel count; a pixel is lost or "
            "double-claimed",
            "claim every opaque pixel exactly once", "claim")
    if m["out_of_bounds"]:
        add("capsuleclaim-pose", "error",
            "%d posed pixels leave the canvas"
            % m["out_of_bounds"],
            "keep every posed pixel on canvas", "pose")
    limits = d.get("constraints") or {}
    cap = limits.get("max_leftover_permille")
    if cap is None or m["leftover_permille"] > int(cap):
        add("capsuleclaim-limits", "error",
            "leftover share %d permille, ceiling %r; "
            "widen a capsule or move a point"
            % (m["leftover_permille"], cap),
            "widen a capsule or move a point", "limits")
    elif int(cap) > 250:
        add("capsuleclaim-loose-leftover", "warning",
            "leftover ceiling %s permille lets a quarter "
            "of the pixels sit outside every capsule; "
            "a tight rig claims inside" % (cap,),
            "declare a leftover ceiling at or under 250 "
            "permille or accept the leftovers", "limits")
    floor = limits.get("min_bone_pixels")
    if floor is None or m["min_bone_pixels"] < int(floor):
        add("capsuleclaim-limits", "error",
            "smallest bone claims %d pixels, floor %r; "
            "a bone that claims nothing is dead weight"
            % (m["min_bone_pixels"], floor),
            "give every bone pixels or drop it", "limits")
    if not m["hold_exact"]:
        add("capsuleclaim-hold", "error",
            "a hold frame differs from the frame it holds",
            "hold the earlier frame pixel-identical",
            "hold")
    try:
        if capsuleclaim_sheet_bytes(d) \
                != capsuleclaim_sheet_bytes(d) \
                or capsuleclaim_ownership_bytes(d) \
                != capsuleclaim_ownership_bytes(d):
            add("capsuleclaim-deterministic", "error",
                "re-render differs; same spec must give "
                "same bytes",
                "make assignment and posing deterministic",
                "deterministic")
    except (ValueError, TypeError, IndexError,
            KeyError) as exc:
        add("capsuleclaim-deterministic", "error",
            "sheet does not re-render: %s" % exc,
            "render the sheet locally", "deterministic")
    licence = d.get("capsuleclaim_licence") or {}
    if licence.get("code") != "MIT":
        add("capsuleclaim-licence", "error",
            "capsuleclaim licence %r; contract is MIT"
            % (licence,),
            "declare the MIT contract", "licence")
    if licence.get("assets_bundled"):
        add("capsuleclaim-licence", "error",
            "code/art assets bundled; the gate carries "
            "the contract, not the art",
            "bundle no code or art", "licence")
    try:
        outputs = capsuleclaim_outputs(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("capsuleclaim-invalid-input", "error", str(exc),
            "declare a bundle outputs can hold", "ship")
        outputs = {}
    declared_out = d.get("outputs") or {}
    for kind in ("ownership", "sheet", "spec",
                 "assignment"):
        got = declared_out.get(kind) or {}
        want = outputs.get(kind) or {}
        if got.get("file") != want.get("file"):
            add("capsuleclaim-ship", "error",
                "%s output %r, gate writes %r"
                % (kind, got.get("file"), want.get("file")),
                "write ownership, sheet, spec and "
                "assignment", "ship")
        elif got.get("hash") != want.get("hash"):
            add("capsuleclaim-ship", "error",
                "%s hash does not recompute from the "
                "real bytes" % kind,
                "ship the recomputed output hashes", "ship")
    if d.get("renderer") not in CAPSULECLAIM_LOCAL:
        add("capsuleclaim-local", "error",
            "renderer %r is not local" % d.get("renderer"),
            "assign and pose locally", "local")
    for key in ("account", "telemetry", "api_key",
                "remote_asset"):
        if d.get(key):
            add("capsuleclaim-local", "error",
                "%s %r declared; local means local"
                % (key, d.get(key)),
                "drop account, telemetry and remote assets",
                "local")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified, facts = False, {}
    try:
        compiled = _capsuleclaim_compile_bundle(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("capsuleclaim-invalid-input", "error", str(exc),
            "declare a bundle the compiler can hold", "ship")
        compiled = None
    if compiled is not None:
        facts = {"opaque": compiled["opaque"],
                 "bones": compiled["bones"],
                 "frames": compiled["frames"],
                 "leftover": compiled["leftover"],
                 "compile_hash": compiled["compile_hash"],
                 "capsuleclaim_ready": not any(
                     f["severity"] == "error"
                     for f in findings)}
        if d.get("compile_hash") is not None \
                and compiled["compile_hash"] \
                != d["compile_hash"]:
            add("capsuleclaim-ship", "error",
                "compile hash does not recompute",
                "ship the recomputed compile", "ship")
            facts["capsuleclaim_ready"] = False
        if complete:
            if rendered != compiled:
                add("capsuleclaim-rendered-mismatch", "error",
                    "rendered capsuleclaim compile differs "
                    "from capsuleclaim_compile output",
                    "ship capsuleclaim_compile(...) "
                    "verbatim", "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in CAPSULECLAIM_STATUSES:
        add("capsuleclaim-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "ship")
    elif status == "failed":
        add("capsuleclaim-output-failed", "error",
            "capsuleclaim marked failed",
            "recompile the claim; do not ship", "ship")
    return findings, complete, verified, facts


def _capsuleclaim_evaluate(d):
    raw, complete, verified, facts = \
        _capsuleclaim_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "capsuleclaim-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without "
                            "a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "capsuleclaim-accept-unknown-code",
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


def _capsuleclaim_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("capsuleclaim bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "stem",
            "width", "height", "palette", "grid",
            "points", "bones", "frames", "constraints",
            "renderer", "capsuleclaim_licence", "account",
            "telemetry", "api_key", "remote_asset",
            "measures", "outputs", "compile_hash")}
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def capsuleclaim_plan(d):
    """تخطّط بوابة capsuleclaim: board/licence/title/
    stem/width/height/palette/grid/points/bones/
    frames/constraints/renderer/capsuleclaim_licence
    + rendered/status/accepted. الجاهزية تحتاج صفر
    أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("capsuleclaim",
                      _capsuleclaim_normalise,
                      _capsuleclaim_evaluate, d)


capsuleclaim_check = _gate_check_fn(
    "capsuleclaim", "a", _capsuleclaim_evaluate,
    "capsuleclaim_coverage",
    doc="تتحقق من قاموس :func:`capsuleclaim_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


capsuleclaim_report = _gate_report_fn(
    "capsuleclaim", capsuleclaim_check,
    doc="نتيجة البوابة + عدّات لكل كود.")


def capsuleclaim_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة
    capsuleclaim الخاصة (الكود ثم الشدة بين قوسين)."""
    result = capsuleclaim_check(plan)
    lines = ["capsuleclaim: %d error(s), %d warning(s), "
             "capsuleclaim_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["capsuleclaim_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"],
                                     f["severity"],
                                     f["message"]))
    return "\n".join(lines)


def capsuleclaim_coverage():
    """ضمانات capsuleclaim التسع، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تعيد الحساب
    بنفسها (التجهيز نقاط مسماة فقط — مفصل ومرساة
    وتماس ومحور — وكل عظمة تصل نقطتين معلنتين
    بنصف قطر موجب وz صحيح ونقاط أو آباء أو أنواع
    مجهولة تحظر، كل بكسل معتم يُطالب به مرة واحدة
    بالضبط بالكبسولة الأصغر خلوصًا إن داخل واحدة
    وإلا بقيةً لأقرب عظمة والتعادل يُكسر بـz ثم
    الاسم فالإسناد حتمي والتغطية تامة، دوران
    ومقياس وإزاحة عظمة لكل إطار حول نقطتها الأولى
    تتركّب عبر سلسلة الأب مع حركة الجذر والبكسلات
    تُعيّن أقرب جار بترتيب z والتصادمات والخارج
    عن الحدود مقاسة، إطار معلن تثبيتًا لإطار أبكر
    يصيّر مطابقًا له بكسلًا، الحدود المعلنة مقاسة
    لا مدّعاة وحصة البقايا تحت سقفها وكل عظمة
    تطالب بحد أدنى معلن على الأقل، إسناد ووضع
    المواصفة نفسها مرتين يعطي ملكية وورقة ومواصفة
    وإسنادًا مطابقة بايتًا، عقد MIT ولا كود ولا رسم
    مدمج أو منسوخ، إسناد ووضع وفحوص محليًا وبلا
    حساب ولا قياس ولا مولّد مستضاف)؛ تطبيق المضيف
    وعيناته ورسمه (Sprite Studio، MIT كما دوّنها
    القلم، عقد فقط) تبقى خارجًا."""
    return _gate_coverage(CAPSULECLAIM_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in CAPSULECLAIM_GUARANTEES])


def _handler(payload):
    """حكم film.capsuleclaim على حزمة معلنة.

    بحمولة فيها title وgrid بلا rendered يُجمَّع
    العقد هنا أولًا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")؛ حزمة
    داخل مفتاح bundle تُفك أولًا."""
    if not isinstance(payload, dict):
        raise ValueError("capsuleclaim needs a dict payload")
    bundle = dict(payload.get("bundle") or payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("grid") is None:
            raise ValueError(
                "capsuleclaim needs rendered, or title+grid")
        bundle["rendered"] = \
            _capsuleclaim_compile_bundle(bundle)
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = capsuleclaim_report(capsuleclaim_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة مطالبة الكبسولات بالبكسلات والتجهيز التلقائي للوضعيات: التجهيز نقاط مسماة فقط — مفصل ومرساة وتماس ومحور — وكل عظمة تصل نقطتين معلنتين بنصف قطر موجب وz صحيح ونقاط أو آباء أو أنواع مجهولة تحظر، وكل بكسل معتم يُطالب به مرة واحدة بالضبط بالكبسولة الأصغر خلوصًا إن داخل واحدة وإلا بقيةً لأقرب عظمة والتعادل يُكسر بـz ثم الاسم فالإسناد حتمي والتغطية تامة، ودوران ومقياس وإزاحة عظمة لكل إطار حول نقطتها الأولى تتركّب عبر سلسلة الأب مع حركة الجذر والبكسلات تُعيّن أقرب جار بترتيب z والتصادمات والخارج عن الحدود مقاسة، وإطار معلن تثبيتًا لإطار أبكر يصيّر مطابقًا له بكسلًا، والحدود المعلنة مقاسة لا مدّعاة وحصة البقايا تحت سقفها وكل عظمة تطالب بحد أدنى معلن على الأقل، وإسناد ووضع المواصفة نفسها مرتين يعطي ملكية وورقة ومواصفة وإسنادًا مطابقة بايتًا، وعقد MIT ولا كود ولا رسم مدمج أو منسوخ، وإسناد ووضع وفحوص محليًا وبلا حساب ولا قياس عن بُعد ولا مولّد مستضاف، والملكية والورقة والمواصفة والإسناد تُشحن حرفيًا مبصومة والبصمات تُعاد من البايتات الحقيقية وورقة وضعيات PNG وخريطة ملكية وبيان وتصدير JSON وCSV قبل الشحن (capsuleclaim named points capsule bones claim leftover pose hold parent chain ownership sheet sprite rig)',
        'board{name}, licence, title, stem, width, height, palette, grid, points, bones, frames, constraints, renderer, capsuleclaim_licence, account, telemetry, api_key, remote_asset, measures, outputs, compile_hash, rendered? | title+grid, accepted?'),
}


def capsuleclaim_demo_bundle():
    # روبوت ميناء 36x28 مرسوم شبكة رموز؛ نقاط مسماة
    # وعظام كبسولات تطالب ببكسلاته، ثم وضعية تلويح
    # (ذراع وساعد عبر سلسلة الأب) وتثبيت لها يثبتان
    # التجهيز.
    width, height = 36, 28
    grid = [["."] * width for _ in range(height)]

    def rect(x, y, w, h, sym):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                grid[yy][xx] = sym

    def disc(cx, cy, r, sym):
        for yy in range(height):
            for xx in range(width):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    grid[yy][xx] = sym

    rect(14, 10, 9, 9, "B")
    rect(14, 10, 9, 2, "W")
    disc(18, 5, 4, "Y")
    rect(16, 4, 2, 2, "K")
    rect(20, 4, 2, 2, "K")
    rect(8, 11, 6, 3, "R")
    rect(23, 11, 6, 3, "R")
    rect(29, 8, 3, 6, "R")
    rect(14, 19, 3, 7, "K")
    rect(20, 19, 3, 7, "K")
    rect(13, 26, 5, 2, "R")
    rect(19, 26, 5, 2, "R")
    bundle = {
        "board": {"name": "capsuleclaim-harbour-robot-demo"},
        "licence": "contract-only",
        "title": "capsuleclaim-harbour-robot-demo",
        "stem": "capsuleclaim/harbour-robot",
        "width": width, "height": height,
        "palette": {"K": [32, 28, 34, 255],
                    "R": [198, 52, 44, 255],
                    "W": [242, 238, 228, 255],
                    "Y": [246, 190, 60, 255],
                    "B": [38, 92, 140, 255]},
        "grid": ["".join(row) for row in grid],
        "points": [
            {"name": "hips", "kind": "joint", "x": 18.5,
             "y": 18.5},
            {"name": "neck", "kind": "joint", "x": 18.5,
             "y": 10.5},
            {"name": "head_top", "kind": "anchor", "x": 18.5,
             "y": 1.5},
            {"name": "shoulder_l", "kind": "joint", "x": 14.5,
             "y": 12.5},
            {"name": "hand_l", "kind": "contact", "x": 8.5,
             "y": 12.5},
            {"name": "shoulder_r", "kind": "joint", "x": 22.5,
             "y": 12.5},
            {"name": "elbow_r", "kind": "joint", "x": 29.5,
             "y": 12.5},
            {"name": "hand_r", "kind": "contact", "x": 30.5,
             "y": 8.5},
            {"name": "knee_l", "kind": "joint", "x": 15.5,
             "y": 22.5},
            {"name": "foot_l", "kind": "contact", "x": 15.5,
             "y": 27.5},
            {"name": "knee_r", "kind": "joint", "x": 21.5,
             "y": 22.5},
            {"name": "foot_r", "kind": "contact", "x": 21.5,
             "y": 27.5}],
        "bones": [
            {"name": "torso", "parent": None, "a": "hips",
             "b": "neck", "radius": 5.0, "z": 1},
            {"name": "head", "parent": "torso", "a": "neck",
             "b": "head_top", "radius": 4.6, "z": 2},
            {"name": "arm_l", "parent": "torso",
             "a": "shoulder_l", "b": "hand_l",
             "radius": 2.2, "z": 3},
            {"name": "arm_r", "parent": "torso",
             "a": "shoulder_r", "b": "elbow_r",
             "radius": 2.2, "z": 3},
            {"name": "forearm_r", "parent": "arm_r",
             "a": "elbow_r", "b": "hand_r",
             "radius": 2.2, "z": 4},
            {"name": "leg_l", "parent": "torso", "a": "hips",
             "b": "foot_l", "radius": 2.6, "z": 0},
            {"name": "leg_r", "parent": "torso", "a": "hips",
             "b": "foot_r", "radius": 2.6, "z": 0}],
        "frames": [
            {"name": "rest", "root": [0, 0], "pose": {}},
            {"name": "wave", "root": [0, -1], "pose": {
                "arm_r": {"deg": -18},
                "forearm_r": {"deg": -28},
                "head": {"deg": 6}}},
            {"name": "wave_hold", "hold_of": "wave",
             "root": [0, -1], "pose": {
                 "arm_r": {"deg": -18},
                 "forearm_r": {"deg": -28},
                 "head": {"deg": 6}}}],
        "constraints": {"max_leftover_permille": 120,
                        "min_bone_pixels": 8},
        "renderer": "capsuleclaim-local",
        "capsuleclaim_licence": {"code": "MIT",
                                 "assets_bundled": False},
        "account": None, "telemetry": None,
        "api_key": None, "remote_asset": None}
    bundle["measures"] = capsuleclaim_measure(bundle)
    bundle["outputs"] = capsuleclaim_outputs(bundle)
    compiled = _capsuleclaim_compile_bundle(bundle)
    bundle["compile_hash"] = compiled["compile_hash"]
    bundle["rendered"] = compiled
    return bundle
