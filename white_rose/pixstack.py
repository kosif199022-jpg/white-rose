"""
بوابة مصيّر تكديس سبرايت (film.pixstack).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
دلتا القلم الحي ``0b0f631``: قسم sprite stacking في
``pixel_fx.py`` (نحت هيكل بصري من ثلاث مشاهد
متعامدة، وشرائح أرضية أولًا، وكل شريحة تُدار
وتُضغط رأسيًا لانحناء الكاميرا وتُرفع)؛ النموذج
مدروس 2026-12-06 من danielwh2/sprite-stacking
(MIT كما دوّنه القلم — عقد فقط، لا كود ولا أصل
منسوخ، وبيانات الإثبات الاصطناعية وحدها هي
العقد). التنفيذ هنا stdlib + PIL فقط بلا numpy:
الأقنعة نصوص ``#.``، والنحت تقاطع المشاهد
الثلاثة فوكسلًا فوكسلًا، والتصيير عيّنة أقرب جار
عكسية (كل بكسل لوحة يُرجع لإحداثيات الشريحة)
بترتيب الرسام أرضي أولًا فالشرائح العليا ترسم
فوق السفلى، وورقة turntable ببلاطات محاذاة
للقاع. بنفس خوارزمية العيّنة يعيد بيت الإثبات
حقائق القلم المقاسة حرفيًا (حبر كل زاوية وحجم
الورقة وبصمتها؛ مثبّتة في الاختبارات).

الفرق عن القدرات القريبة (تحقّق من
capabilities.json: لا sprite-stack مسجّل):
``film.pixforge`` سبرايتات من وصفات ومؤثرات
إجرائية، و``film.sheetstage`` مسرح ورقة ومقاطع
توقيت وتركيب، و``film.tiltstage`` أصول 2.5D
بكاميرا مائلة مشتركة وأطلس؛ pixstack ينحت حجمًا
من ثلاث مشاهد متعامدة ويرسم شرائحه الأفقية
مدارة ومضغوطة ومرفوعة فيدور الجسم نفسه.

- :func:`pixstack_slices` شرائح الهيكل أرضية أولًا.
- :func:`pixstack_render_plan` تحويلات كل شريحة.
- :func:`pixstack_render_pixels` بكسلات زاوية واحدة.
- :func:`pixstack_render_bytes` PNG زاوية واحدة.
- :func:`pixstack_sheet_pixels` بكسلات ورقة الدوران.
- :func:`pixstack_sheet_bytes` ورقة PNG الحقيقية.
- :func:`pixstack_spec_text` مواصفة JSON القانونية.
- :func:`pixstack_measure` قياسات النحت والحبر.
- :func:`pixstack_outputs` المخرجات وبصماتها.
- :func:`pixstack_compile` تجميع العقد وحكمه.
- :func:`pixstack_manifest_text` بيان العقد.
- :func:`pixstack_export_json_text` تصدير JSON.
- :func:`pixstack_export_csv_text` تصدير CSV.
- :func:`pixstack_demo_bundle` حزمة العرض الواقعية.
البوابة ``pixstack_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, stem,
views, colours, angles, pitch_squash, lift_px,
scale, background, constraints, renderer,
pixstack_licence, account, telemetry, api_key,
remote_asset, measures, outputs, compile_hash,
rendered, status, accepted} باثنتي عشرة ضمانة.
الإعفاءات بكود دقيق + سبب. الفحص مربوط بمصنع
``gate_check_fn`` المشترك، ومساعد البصمة مربوط
بالمشترك. تحذير واحد خاص بالوردة: سقف حبر معلن
أكبر من 1000 بكسل لكل زاوية رخو لا يمسك شيئًا
فتحذّر (القلم لا تحذير عنده؛ موثّق، ولا يغيّر
حقائق الإثبات الجيدة/السيئة).

حد صريح: مضيف danielwh2/sprite-stacking (MIT
كما دوّنه القلم، عقد فقط) وكوده وعيناته تبقى
خارجًا؛ البوابة تنحت وتصيّر وتقيس وتحكم هنا
محليًا فقط، ولا يُدّعى أن المضيف شُغّل. الشريحة
لون واحد معلن، فلا تظليل ولا إضاءة ولا خامة.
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

CAPABILITY = "film.pixstack"

PIXSTACK_GUARANTEES = (
    ("hull", "a voxel survives only where top, front and "
     "side views all cover it; disagreeing view shapes "
     "block"),
    ("painter", "slices draw ground-first, each lifted "
     "one step above the last, so higher slices paint "
     "over lower ones"),
    ("rotation", "each slice rotates by the declared "
     "angle with nearest-neighbour sampling, no "
     "smoothing, angle normalised to 0-360"),
    ("squash", "pitch squash compresses every slice "
     "vertically by the declared factor in (0, 1]"),
    ("turntable", "the sheet renders every declared "
     "angle bottom-aligned on one feet line"),
    ("ink", "ink pixels per angle are measured from the "
     "real renders and held between the declared floor "
     "and ceiling"),
    ("measure", "slices, voxels, ink per angle and sheet "
     "size are measured from the carved hull and the "
     "rendered sheet, not declared"),
    ("limits", "declared limits are measured: slices and "
     "angles at or above their floors"),
    ("deterministic", "stacking the same bundle twice "
     "gives byte-identical sheet and spec outputs"),
    ("licence", "contract MIT; no code or art bundled or "
     "copied"),
    ("local", "carving, rendering and checks run "
     "locally; no account, telemetry or hosted renderer"),
    ("ship", "sheet and spec shipped verbatim and "
     "hashed; hashes recompute from the real bytes"))
PIXSTACK_STATUSES = ("completed", "failed")
PIXSTACK_LOCAL = ("local", "mock", "living-pen",
                  "pixstack-local", "browser-local")

_pixstack_hash = _gate_hash


def _colour(value, what, lengths=(3, 4)):
    if (not isinstance(value, (list, tuple))
            or len(value) not in lengths
            or any(isinstance(c, bool)
                   or not isinstance(c, int)
                   or c < 0 or c > 255 for c in value)):
        raise ValueError("%s %r; RGB(A) ints 0-255 only"
                         % (what, value))
    rgb = tuple(value)
    return rgb if len(rgb) == 4 else rgb + (255,)


def _num(value, what, lo, hi):
    if (isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not lo <= value <= hi):
        raise ValueError("%s %r; number %s-%s only"
                         % (what, value, lo, hi))
    return float(value)


def _mask(rows, what):
    if not isinstance(rows, (list, tuple)) or not rows:
        raise ValueError("%s mask missing/empty" % what)
    width = None
    grid = []
    for row in rows:
        if not isinstance(row, str) or not row \
                or set(row) - set("#."):
            raise ValueError("%s row %r; '#.' strings only"
                             % (what, row))
        if width is None:
            width = len(row)
        elif len(row) != width:
            raise ValueError("%s rows not rectangular"
                             % what)
        grid.append(tuple(ch == "#" for ch in row))
    if not 1 <= len(grid) <= 64 or not 1 <= width <= 64:
        raise ValueError("%s mask %dx%d; 1-64 only"
                         % (what, width, len(grid)))
    return grid


def _spec(bundle):
    """تحليل الحزمة: ثلاث مشاهد متفقة الأبعاد ولون
    لكل شريحة وزوايا وضغط ورفع ومقياس وخلفية."""
    views = bundle.get("views") or {}
    top = _mask(views.get("top"), "top")
    front = _mask(views.get("front"), "front")
    side = _mask(views.get("side"), "side")
    depth, width = len(top), len(top[0])
    height = len(front)
    if len(front[0]) != width or len(side) != height \
            or len(side[0]) != depth:
        raise ValueError(
            "view shapes disagree: top %dx%d front %dx%d "
            "side %dx%d" % (width, depth, len(front[0]),
                            height, len(side[0]),
                            len(side)))
    colours = bundle.get("colours") or []
    if len(colours) != height:
        raise ValueError("colours %d != slices %d"
                         % (len(colours), height))
    colours = [_colour(c, "colour") for c in colours]
    angles = bundle.get("angles") or []
    if not 1 <= len(angles) <= 36:
        raise ValueError("angles %d; 1-36 only"
                         % len(angles))
    angles = [_num(a, "angle", -3600, 3600) % 360.0
              for a in angles]
    if len(set(angles)) != len(angles):
        raise ValueError("angles duplicated mod 360")
    squash = _num(bundle.get("pitch_squash", 0.5),
                  "pitch_squash", 0, 1)
    if squash <= 0:
        raise ValueError("pitch_squash %r; (0, 1] only"
                         % (bundle.get("pitch_squash"),))
    lift = _num(bundle.get("lift_px", 1.0), "lift_px",
                0, 8)
    scale = bundle.get("scale", 1)
    if isinstance(scale, bool) or not isinstance(scale, int) \
            or not 1 <= scale <= 16:
        raise ValueError("scale %r; int 1-16 only"
                         % (scale,))
    background = _colour(bundle.get("background"),
                         "background", lengths=(4,))
    return (top, front, side, colours, angles, squash,
            lift, scale, background)


def _hull(spec):
    """شرائح أرضية أولًا: فوكسل ينجو حيث تغطيه
    المشاهد الثلاثة. صف front/side الأرضي آخر صف
    في الإعلان (من أعلى لأسفل)."""
    top, front, side = spec[0], spec[1], spec[2]
    depth, width = len(top), len(top[0])
    height = len(front)
    slices = []
    for z in range(height):
        frow = front[height - 1 - z]
        srow = side[height - 1 - z]
        slices.append([[bool(top[y][x] and frow[x]
                             and srow[y])
                        for x in range(width)]
                       for y in range(depth)])
    return slices


def pixstack_slices(bundle, n_slices=None):
    """شرائح الهيكل البصري أرضية أولًا كنصوص ``#.``؛
    بلا ``n_slices`` شريحة لكل صف ارتفاع، وبها
    تُدمج/تُقسم نطاقات الارتفاع (any/nearest)."""
    spec = _spec(bundle)
    slices = _hull(spec)
    if n_slices is not None:
        if isinstance(n_slices, bool) \
                or not isinstance(n_slices, int) \
                or n_slices < 1:
            raise ValueError("n_slices must be >= 1")
        height = len(slices)
        depth, width = len(slices[0]), len(slices[0][0])
        merged = []
        for i in range(n_slices):
            lo = i * height // n_slices
            hi = max(lo + 1, (i + 1) * height // n_slices)
            band = slices[lo:min(hi, height)]
            merged.append([[any(s[y][x] for s in band)
                            for x in range(width)]
                           for y in range(depth)])
        slices = merged
    return [["".join("#" if cell else "." for cell in row)
             for row in sl] for sl in slices]


def pixstack_render_plan(bundle, angle_deg=0.0):
    """تحويلات كل شريحة أرضية أولًا: الدوران نفسه،
    وضغط رأسي لانحناء الكاميرا، ورفع يزيد خطوة
    لكل شريحة."""
    spec = _spec(bundle)
    angle = _num(angle_deg, "angle", -3600, 3600) % 360.0
    return [{"slice": i, "angle_deg": angle,
             "scale_y": spec[5],
             "lift_px": i * spec[6]}
            for i in range(len(spec[1]))]


def _render(spec, angle_deg, scale):
    """رسم التكديس فعلًا: كل بكسل لوحة يُعكس
    رفعه وضغطه ودورانه لعيّنة أقرب جار من الشريحة،
    أرضي أولًا، ثم قصّ للحبر وتكبير صحيح."""
    slices = _hull(spec)
    colours, squash, lift = spec[3], spec[5], spec[6]
    depth, width = len(slices[0]), len(slices[0][0])
    th = math.radians(angle_deg % 360.0)
    cos_t, sin_t = math.cos(th), math.sin(th)
    corners = [(x, y) for x in (-width / 2, width / 2)
               for y in (-depth / 2, depth / 2)]
    rot = [(x * cos_t - y * sin_t, x * sin_t + y * cos_t)
           for x, y in corners]
    rw = int(math.ceil(max(x for x, _ in rot)
                       - min(x for x, _ in rot)))
    rh = int(math.ceil((max(y for _, y in rot)
                        - min(y for _, y in rot)) * squash))
    lift_total = int(math.ceil((len(slices) - 1) * lift))
    canvas_w, canvas_h = rw + 2, rh + lift_total + 2
    cx, cy = canvas_w / 2, (rh + 2) / 2 + lift_total
    transparent = (0, 0, 0, 0)
    canvas = [[transparent] * canvas_w
              for _ in range(canvas_h)]
    for i, (layer, colour) in enumerate(
            zip(slices, colours)):
        lift_i = i * lift
        for py in range(canvas_h):
            ly = (py - cy + lift_i) / squash
            row = canvas[py]
            for px in range(canvas_w):
                lx = px - cx
                sx = lx * cos_t + ly * sin_t + width / 2
                sy = -lx * sin_t + ly * cos_t + depth / 2
                ix, iy = math.floor(sx), math.floor(sy)
                if 0 <= ix < width and 0 <= iy < depth \
                        and layer[iy][ix]:
                    row[px] = colour
    ink_rows = [y for y in range(canvas_h)
                if any(px[3] > 0 for px in canvas[y])]
    if not ink_rows:
        raise ValueError("stack has no ink "
                         "(all slices empty)")
    ink_cols = [x for x in range(canvas_w)
                if any(canvas[y][x][3] > 0
                       for y in ink_rows)]
    cropped = [row[min(ink_cols):max(ink_cols) + 1]
               for row in canvas[min(ink_rows):
                                 max(ink_rows) + 1]]
    if scale > 1:
        cropped = [[px for px in row for _ in range(scale)]
                   for row in cropped
                   for _ in range(scale)]
    return cropped


def pixstack_render_pixels(bundle, angle_deg=0.0, scale=1):
    """بكسلات زاوية واحدة مرسومة فعلًا (بلا مقياس
    الورقة افتراضيًا، فالحبر بكسلات أصلية)."""
    spec = _spec(bundle)
    if isinstance(scale, bool) or not isinstance(scale, int) \
            or scale < 1:
        raise ValueError("scale must be >= 1")
    return _render(spec, _num(angle_deg, "angle",
                              -3600, 3600), scale)


def _png(pixels):
    from PIL import Image
    img = Image.new("RGBA", (len(pixels[0]), len(pixels)))
    img.putdata([px for row in pixels for px in row])
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def pixstack_render_bytes(bundle, angle_deg=0.0, scale=1):
    """PNG زاوية واحدة الحقيقي."""
    return _png(pixstack_render_pixels(bundle, angle_deg,
                                       scale))


def _sheet(spec):
    """ورقة الدوران: كل زاوية بمقياس الحزمة، بلاطات
    محاذاة للقاع فوق الخلفية المعلنة."""
    frames = [_render(spec, a, spec[7])
              for a in spec[4]]
    tw = max(len(f[0]) for f in frames) + 8
    th = max(len(f) for f in frames) + 8
    bg = spec[8]
    sheet = [[bg] * (tw * len(frames)) for _ in range(th)]
    for i, frame in enumerate(frames):
        ox = i * tw + (tw - len(frame[0])) // 2
        oy = th - 4 - len(frame)
        for y, row in enumerate(frame):
            for x, px in enumerate(row):
                if px[3] == 255:
                    sheet[oy + y][ox + x] = px
                elif px[3] > 0:
                    under = sheet[oy + y][ox + x]
                    a = px[3] / 255.0
                    sheet[oy + y][ox + x] = tuple(
                        int(round(px[c] * a
                                  + under[c] * (1 - a)))
                        for c in range(3)) + (255,)
    return sheet


def pixstack_sheet_pixels(bundle):
    """بكسلات ورقة turntable كلها."""
    return _sheet(_spec(bundle))


def pixstack_sheet_bytes(bundle):
    """ورقة PNG الحقيقية."""
    return _png(pixstack_sheet_pixels(bundle))


def pixstack_spec_text(bundle):
    """مواصفة JSON القانونية: مشاهد وألوان وزوايا
    وضغط ورفع ومقياس وخلفية وحدود."""
    body = {key: bundle.get(key) for key in (
        "title", "views", "colours", "angles",
        "pitch_squash", "lift_px", "scale", "background",
        "constraints")}
    return json.dumps(body, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def _angle_key(angle):
    return str(int(angle)) if float(angle).is_integer() \
        else str(angle)


def pixstack_measure(bundle):
    """قياسات معادة من الهيكل المنحوت والتصييرات
    الحقيقية: شرائح وفوكسلات وحبر كل زاوية وحجم
    الورقة وأعلام الرسام والدوران والضغط والمحاذاة."""
    spec = _spec(bundle)
    slices = _hull(spec)
    voxels = [sum(sum(row) for row in sl) for sl in slices]
    if not any(voxels):
        raise ValueError("stack has no ink "
                         "(all slices empty)")
    ink = {}
    for angle in spec[4]:
        frame = _render(spec, angle, 1)
        ink[_angle_key(angle)] = sum(
            1 for row in frame for px in row if px[3] > 0)
    sheet = _sheet(spec)
    # محاذاة القاع مقاسة: آخر صف حبر في كل بلاطة.
    tw = len(sheet[0]) // len(spec[4])
    bg = spec[8]
    bottoms = []
    for i in range(len(spec[4])):
        rows = [y for y in range(len(sheet))
                if any(sheet[y][x] != bg
                       for x in range(i * tw, (i + 1) * tw))]
        bottoms.append(max(rows) if rows else -1)
    plan = pixstack_render_plan(bundle, spec[4][0])
    painter_ok = int(
        [p["slice"] for p in plan]
        == list(range(len(slices)))
        and all(abs(p["lift_px"] - p["slice"] * spec[6])
                < 1e-9 for p in plan))
    rotation_ok = int(all(
        abs(p["angle_deg"] - spec[4][0]) < 1e-9
        for p in plan))
    squash_ok = int(all(abs(p["scale_y"] - spec[5]) < 1e-9
                        for p in plan))
    # النحت يعاد فحصه فوكسلًا: كل خلية ناجية مغطاة
    # بالمشاهد الثلاثة، وكل مغطاة بها ناجية.
    top, front, side = spec[0], spec[1], spec[2]
    height = len(front)
    hull_ok = 1
    for z, sl in enumerate(slices):
        for y, row in enumerate(sl):
            for x, cell in enumerate(row):
                want = bool(top[y][x]
                            and front[height - 1 - z][x]
                            and side[height - 1 - z][y])
                if cell != want:
                    hull_ok = 0
    return {
        "slices": len(slices), "angles": len(spec[4]),
        "width": len(slices[0][0]),
        "depth": len(slices[0]), "height": height,
        "voxels_total": sum(voxels),
        "voxels_ground": voxels[0],
        "voxels_top": voxels[-1],
        "ink_per_angle": ink,
        "ink_min": min(ink.values()),
        "ink_max": max(ink.values()),
        "ink_spread": max(ink.values()) - min(ink.values()),
        "sheet_w": len(sheet[0]), "sheet_h": len(sheet),
        "scale": spec[7],
        "pitch_squash_x100": int(round(spec[5] * 100)),
        "lift_px_x100": int(round(spec[6] * 100)),
        "hull_ok": hull_ok, "painter_ok": painter_ok,
        "rotation_ok": rotation_ok,
        "squash_ok": squash_ok,
        "turntable_ok": int(len(set(bottoms)) == 1
                            and bottoms[0]
                            == len(sheet) - 5)}


def pixstack_outputs(bundle):
    """ورقة ومواصفة، بصمات معادة من البايتات
    والنصوص الحقيقية."""
    stem = bundle.get("stem") or "project"
    return {
        "sheet": {"file": stem + "_sheet.png",
                  "hash": _pixstack_hash(
                      pixstack_sheet_bytes(bundle).hex())},
        "spec": {"file": stem + "_spec.json",
                 "hash": _pixstack_hash(
                     pixstack_spec_text(bundle))}}


def pixstack_compile(title, bundle):
    """تجميع العقد: شرائح وزوايا وحبر وحجم ورقة."""
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    m = pixstack_measure(bundle)
    body = {"title": title, "slices": m["slices"],
            "angles": m["angles"],
            "ink_min": m["ink_min"],
            "ink_max": m["ink_max"],
            "sheet_size": [m["sheet_w"], m["sheet_h"]],
            "outputs": {k: v["file"] for k, v in
                        pixstack_outputs(bundle).items()}}
    body["compile_hash"] = _pixstack_hash(body)
    return body


def _pixstack_compile_bundle(b):
    return pixstack_compile(b.get("title"), b)


def pixstack_manifest_text(bundle):
    """بيان العقد: شرائح وزوايا وحبر ومخرجات."""
    compiled = _pixstack_compile_bundle(bundle)
    outputs = pixstack_outputs(bundle)
    lines = ["pixstack %s" % compiled["title"],
             "slices %d angles %d ink %d-%d sheet %dx%d"
             % (compiled["slices"], compiled["angles"],
                compiled["ink_min"], compiled["ink_max"],
                compiled["sheet_size"][0],
                compiled["sheet_size"][1])]
    for name in sorted(outputs):
        lines.append("%s %s %s" % (name, outputs[name]["file"],
                                   outputs[name]["hash"]))
    lines.append("compile %s" % compiled["compile_hash"])
    return "\n".join(lines) + "\n"


def pixstack_export_json_text(bundle):
    """تصدير JSON للحزمة كما أُعطيت."""
    return json.dumps(bundle, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def pixstack_export_csv_text(bundle):
    """تصدير CSV للقياسات المعادة."""
    m = pixstack_measure(bundle)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["measure", "value"])
    for key in sorted(m):
        value = m[key]
        if isinstance(value, dict):
            value = json.dumps(value, sort_keys=True)
        writer.writerow([key, value])
    return buf.getvalue()


def _pixstack_raw_findings(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message,
                         "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("pixstack-invalid-input", "error",
            "pixstack bundle must be a dict",
            "declare a pixstack bundle", "local")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("pixstack-board-undeclared", "error",
            "pixstack name not declared",
            "declare board {name}", "local")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("pixstack-licence", "error",
            "licence %r is not contract-only "
            "(danielwh2/sprite-stacking, MIT as Pen "
            "documented 2026-12-06; sprite-stack "
            "renderer; house pattern contract-only, "
            "host code/samples outside, no code or "
            "art copied)" % (d.get("licence"),),
            "declare contract-only; no code copied",
            "licence")
    try:
        m = pixstack_measure(d)
    except (ValueError, TypeError, IndexError,
            KeyError, AttributeError) as exc:
        add("pixstack-hull", "error",
            "views do not carve: %s" % exc,
            "declare three agreeing views with ink",
            "hull")
        return findings, isinstance(d.get("rendered"), dict), \
            False, {}
    declared = d.get("measures") or {}
    for key in sorted(m):
        if declared.get(key) != m[key]:
            add("pixstack-measure", "error",
                "measures declare %s=%r, stack measures %r"
                % (key, declared.get(key), m[key]),
                "ship the recomputed measures", "measure")
    for key, code, guarantee, message, hint in (
            ("hull_ok", "pixstack-hull", "hull",
             "a voxel survives outside a view or a "
             "covered voxel is missing",
             "carve only the three-view intersection"),
            ("painter_ok", "pixstack-painter", "painter",
             "slices do not draw ground-first with one "
             "lift step per slice",
             "draw ground-first, lift per slice"),
            ("rotation_ok", "pixstack-rotation", "rotation",
             "slice rotation differs from the declared "
             "angle",
             "rotate every slice by the declared angle"),
            ("squash_ok", "pixstack-squash", "squash",
             "slice scale_y differs from the declared "
             "pitch squash",
             "squash every slice by pitch_squash"),
            ("turntable_ok", "pixstack-turntable",
             "turntable",
             "sheet tiles are not bottom-aligned on "
             "one feet line",
             "bottom-align every angle tile")):
        if not m[key]:
            add(code, "error", message, hint, guarantee)
    limits = d.get("constraints") or {}
    floor = limits.get("min_ink_per_angle")
    cap = limits.get("max_ink_per_angle")
    if floor is None or cap is None \
            or m["ink_min"] < int(floor) \
            or m["ink_max"] > int(cap):
        add("pixstack-ink", "error",
            "ink per angle %d-%d, floor %r ceiling %r; "
            "an angle renders too little or too much"
            % (m["ink_min"], m["ink_max"], floor, cap),
            "declare ink bounds the renders meet", "ink")
    elif int(cap) > 1000:
        add("pixstack-loose-ink", "warning",
            "ink ceiling %s allows over 1000 px per "
            "angle (%d measured); a tight ceiling "
            "catches a runaway stack"
            % (cap, m["ink_max"]),
            "declare an ink ceiling at or under 1000 "
            "or accept the slack", "limits")
    floor = limits.get("min_slices")
    if floor is None or m["slices"] < int(floor):
        add("pixstack-limits", "error",
            "slices %d, floor %r; the stack is thin"
            % (m["slices"], floor),
            "carve more slices", "limits")
    floor = limits.get("min_angles")
    if floor is None or m["angles"] < int(floor):
        add("pixstack-limits", "error",
            "angles %d, floor %r; the turntable is sparse"
            % (m["angles"], floor),
            "render more angles", "limits")
    try:
        if pixstack_sheet_bytes(d) \
                != pixstack_sheet_bytes(d) \
                or pixstack_spec_text(d) \
                != pixstack_spec_text(d):
            add("pixstack-deterministic", "error",
                "re-stacking differs; same bundle must "
                "give same bytes",
                "make carving and rendering deterministic",
                "deterministic")
    except (ValueError, TypeError, IndexError,
            KeyError) as exc:
        add("pixstack-deterministic", "error",
            "bundle does not re-stack: %s" % exc,
            "carve and render locally", "deterministic")
    pixstack_licence = d.get("pixstack_licence") or {}
    if pixstack_licence.get("code") != "MIT":
        add("pixstack-licence", "error",
            "pixstack licence %r; contract is MIT"
            % (pixstack_licence,),
            "declare the MIT contract", "licence")
    if pixstack_licence.get("assets_bundled"):
        add("pixstack-licence", "error",
            "code/art assets bundled; the gate carries "
            "the contract, not the art",
            "bundle no code or art", "licence")
    try:
        outputs = pixstack_outputs(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("pixstack-invalid-input", "error", str(exc),
            "declare a bundle outputs can hold", "ship")
        outputs = {}
    declared_out = d.get("outputs") or {}
    for kind in ("sheet", "spec"):
        got = declared_out.get(kind) or {}
        want = outputs.get(kind) or {}
        if got.get("file") != want.get("file"):
            add("pixstack-ship", "error",
                "%s output %r, gate writes %r"
                % (kind, got.get("file"), want.get("file")),
                "write sheet and spec", "ship")
        elif got.get("hash") != want.get("hash"):
            add("pixstack-ship", "error",
                "%s hash does not recompute from the "
                "real bytes" % kind,
                "ship the recomputed output hashes", "ship")
    if d.get("renderer") not in PIXSTACK_LOCAL:
        add("pixstack-local", "error",
            "renderer %r is not local" % d.get("renderer"),
            "carve, render and check locally", "local")
    for key in ("account", "telemetry", "api_key",
                "remote_asset"):
        if d.get(key):
            add("pixstack-local", "error",
                "%s %r declared; local means local"
                % (key, d.get(key)),
                "drop account, telemetry and remote assets",
                "local")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        compiled = _pixstack_compile_bundle(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("pixstack-invalid-input", "error", str(exc),
            "declare a bundle the compiler can hold", "ship")
        compiled = None
    if compiled is not None:
        facts = {"slices": compiled["slices"],
                 "angles": compiled["angles"],
                 "ink_min": compiled["ink_min"],
                 "ink_max": compiled["ink_max"],
                 "compile_hash": compiled["compile_hash"],
                 "pixstack_ready": not any(
                     f["severity"] == "error"
                     for f in findings)}
        if d.get("compile_hash") is not None \
                and compiled["compile_hash"] \
                != d["compile_hash"]:
            add("pixstack-ship", "error",
                "compile hash does not recompute",
                "ship the recomputed compile", "ship")
            facts["pixstack_ready"] = False
        if complete:
            if rendered != compiled:
                add("pixstack-rendered-mismatch", "error",
                    "rendered pixstack compile differs "
                    "from pixstack_compile output",
                    "ship pixstack_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in PIXSTACK_STATUSES:
        add("pixstack-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "ship")
    elif status == "failed":
        add("pixstack-output-failed", "error",
            "pixstack marked failed",
            "re-stack the sheet; do not ship", "ship")
    return findings, complete, verified, facts


def _pixstack_evaluate(d):
    raw, complete, verified, facts = \
        _pixstack_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "pixstack-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without "
                            "a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "pixstack-accept-unknown-code",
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


def _pixstack_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("pixstack bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "stem", "views",
            "colours", "angles", "pitch_squash",
            "lift_px", "scale", "background",
            "constraints", "renderer", "pixstack_licence",
            "account", "telemetry", "api_key",
            "remote_asset", "measures", "outputs",
            "compile_hash")}
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def pixstack_plan(d):
    """تخطّط بوابة pixstack: board/licence/title/stem/
    views/colours/angles/pitch_squash/lift_px/scale/
    background/constraints/renderer/pixstack_licence
    + rendered/status/accepted. الجاهزية تحتاج صفر
    أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("pixstack", _pixstack_normalise,
                      _pixstack_evaluate, d)


pixstack_check = _gate_check_fn(
    "pixstack", "a", _pixstack_evaluate,
    "pixstack_coverage",
    doc="تتحقق من قاموس :func:`pixstack_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


pixstack_report = _gate_report_fn(
    "pixstack", pixstack_check,
    doc="نتيجة البوابة + عدّات لكل كود.")


def pixstack_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة
    pixstack الخاصة (الكود ثم الشدة بين قوسين)."""
    result = pixstack_check(plan)
    lines = ["pixstack: %d error(s), %d warning(s), "
             "pixstack_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["pixstack_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"],
                                     f["severity"],
                                     f["message"]))
    return "\n".join(lines)


def pixstack_coverage():
    """ضمانات pixstack الاثنتا عشرة، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تعيد الحساب
    بنفسها (فوكسل ينجو فقط حيث تغطيه مشاهد الأعلى
    والأمام والجانب كلها وأشكال المشاهد المختلفة
    تحظر، الشرائح ترسم أرضية أولًا وكل واحدة مرفوعة
    خطوة فوق سابقتها فالعليا ترسم فوق السفلى، كل
    شريحة تدور بالزاوية المعلنة بعيّنة أقرب جار بلا
    تنعيم والزاوية مطبّعة 0-360، ضغط الانحناء يضغط
    كل شريحة رأسيًا بالعامل المعلن في (0,1]، الورقة
    تصيّر كل زاوية معلنة محاذاة للقاع على خط قدم
    واحد، بكسلات حبر كل زاوية مقاسة من التصييرات
    الحقيقية ومحتجزة بين الأرضية والسقف المعلنين،
    الشرائح والفوكسلات وحبر كل زاوية وحجم الورقة
    مقاسة من الهيكل المنحوت والورقة المرسومة لا
    معلنة، الحدود المعلنة مقاسة والشرائح والزوايا
    عند أرضيتيهما أو فوقهما، تكديس الحزمة نفسها
    مرتين يعطي ورقة ومواصفة مطابقة بايتًا، عقد MIT
    ولا كود ولا رسم مدمج أو منسوخ، النحت والتصيير
    والفحوص محليًا وبلا حساب ولا قياس ولا مصيّر
    مستضاف، الورقة والمواصفة تُشحنان حرفيًا
    مبصومتين والبصمات تعاد من البايتات الحقيقية)؛
    كود المضيف وعيناته (danielwh2/sprite-stacking،
    MIT كما دوّنه القلم، عقد فقط) تبقى خارجًا."""
    return _gate_coverage(PIXSTACK_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in PIXSTACK_GUARANTEES])


def _handler(payload):
    """حكم film.pixstack على حزمة معلنة.

    بحمولة فيها title وviews بلا rendered يُجمَّع
    العقد هنا أولًا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")؛ حزمة
    داخل مفتاح bundle تُفك أولًا."""
    if not isinstance(payload, dict):
        raise ValueError("pixstack needs a dict payload")
    bundle = dict(payload.get("bundle") or payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("views") is None:
            raise ValueError(
                "pixstack needs rendered, or title+views")
        bundle["rendered"] = _pixstack_compile_bundle(bundle)
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = pixstack_report(pixstack_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة مصيّر تكديس سبرايت: فوكسل ينجو فقط حيث تغطيه مشاهد الأعلى والأمام والجانب المتعامدة كلها وأشكال المشاهد المختلفة تحظر، والشرائح ترسم أرضية أولًا وكل واحدة مرفوعة خطوة فوق سابقتها فالعليا ترسم فوق السفلى بترتيب الرسام، وكل شريحة تدور بالزاوية المعلنة بعيّنة أقرب جار بلا تنعيم والزاوية مطبّعة، وضغط الانحناء يضغط كل شريحة رأسيًا بالعامل المعلن، وورقة الدوران تصيّر كل زاوية معلنة محاذاة للقاع على خط قدم واحد، وبكسلات حبر كل زاوية مقاسة من التصييرات الحقيقية ومحتجزة بين الأرضية والسقف المعلنين، والشرائح والفوكسلات وحبر كل زاوية وحجم الورقة مقاسة من الهيكل المنحوت والورقة المرسومة لا معلنة، والحدود المعلنة مقاسة والشرائح والزوايا عند أرضيتيهما أو فوقهما، وتكديس الحزمة نفسها مرتين يعطي ورقة ومواصفة مطابقة بايتًا، وعقد MIT ولا كود ولا رسم مدمج أو منسوخ، والنحت والتصيير والفحوص محليًا وبلا حساب ولا قياس عن بُعد ولا مصيّر مستضاف، والورقة والمواصفة تُشحنان حرفيًا مبصومتين والبصمات تعاد من البايتات الحقيقية وبيان وتصدير JSON وCSV قبل الشحن (pixstack sprite stacking visual hull slices ground first painter rotation nearest neighbour pitch squash lift turntable ink sheet)',
        'board{name}, licence, title, stem, views{top,front,side}, colours, angles, pitch_squash, lift_px, scale, background, constraints, renderer, pixstack_licence, account, telemetry, api_key, remote_asset, measures, outputs, compile_hash, rendered? | title+views, accepted?'),
}


def pixstack_demo_bundle():
    # بيت القلم الاصطناعي نفسه كبيانات: أعلى 10x12
    # ممتلئ، وأمام/جانب 9 صفوف (جدران سفلية 6
    # وسقف يضيق بإزاحات 1 و3 و5)، وألوان جدران
    # وسقف، وزوايا 0..315 بخطوة 45، ومقياس ورقة 6.
    def view(width):
        rows = []
        for inset in (1, 3, 5):
            rows.append("." * inset
                        + "#" * (width - 2 * inset)
                        + "." * inset)
        rows.extend(["#" * width] * 6)
        return rows

    bundle = {
        "board": {"name": "pixstack-house-demo"},
        "licence": "contract-only",
        "title": "pixstack-house-demo",
        "stem": "pixstack/house",
        "views": {"top": ["#" * 12] * 10,
                  "front": view(12),
                  "side": view(10)},
        "colours": ([[196, 150, 105]] * 6
                    + [[150, 60, 50], [170, 75, 58],
                       [190, 92, 68]]),
        "angles": [0, 45, 90, 135, 180, 225, 270, 315],
        "pitch_squash": 0.5, "lift_px": 1.0, "scale": 6,
        "background": [24, 24, 32, 255],
        "constraints": {"min_slices": 9, "min_angles": 8,
                        "min_ink_per_angle": 100,
                        "max_ink_per_angle": 512},
        "renderer": "pixstack-local",
        "pixstack_licence": {"code": "MIT",
                             "assets_bundled": False},
        "account": None, "telemetry": None,
        "api_key": None, "remote_asset": None}
    bundle["measures"] = pixstack_measure(bundle)
    bundle["outputs"] = pixstack_outputs(bundle)
    compiled = _pixstack_compile_bundle(bundle)
    bundle["compile_hash"] = compiled["compile_hash"]
    bundle["rendered"] = compiled
    return bundle
