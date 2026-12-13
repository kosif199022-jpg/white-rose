"""
بوابة خريطة نورمال وإعادة إضاءة سبرايت من حقل ارتفاع
(film.normlit).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``normlit`` في القلم الحي: أفكار سير عمل
مدروسة 2026-12-13 من JaySpiffy/GameAssetStudio
(MIT كما دوّنها القلم من README — استوديو أصول
ثنائية الأبعاد محلي يعلن إضاءة خرائط نورمال
ثنائية الأبعاد إلى جانب بلاطاته التلقائية) ومن
xikhar/pixelcore (MIT كما دوّنها القلم من كتابات
الويب — فن بكسل مضاء طبقي تُحسب إضاءته ولا
تُرسم)؛ الاستوديو والمولّدات والمضيفات تبقى
خارجًا، عقد فقط. لا كود ولا مواصفة ولا رسم منسوخ
عدا بيانات الإثبات الاصطناعية نفسها التي هي
العقد. البوابة تشتق فعلًا نورمال كل بكسل معتم من
تدرّج سوبل لحقل الارتفاع المعلن وتطبّعه لوحدة
الطول، وترمّزه خريطة نورمال بفضاء المماس، وتعيد
إضاءة السبرايت تحت ضوء اتجاهي معلن (محيط +
منتشر + لمعان نصف-متجه) من النورمالات نفسها،
وتقيس الناتج بكسلًا ببكسل: وحدة النورمالات،
حفظ الألفا والخلفية، انقسام المضيء والظل،
وانقلاب مرآة الضوء. حقل رخصة الكود في حزمة
القلم (``licence`` قاموس) يُحمل هنا باسم
``normlit_licence`` لأن ``licence`` في نمط
الوردة هو عقد النقل نفسه؛ تصدير JSON بصيغة
حزمة القلم يعيد التسمية، ولا تتغير أي بصمة
إثبات.

الفرق عن القدرات القريبة (تحقّق من
capabilities.json: لا مكافئ مسجّل):
``film.tile47`` أطلس بلاطات تلقائية،
و``look``/``look_grade`` درجات لون،
و``film.cosprite`` و``film.sprite_manifest``
دفاتر وبيانات سبرايت؛ normlit تشتق نورمالات
حقل ارتفاع وترمّزها وتعيد الإضاءة وتقيس
انقلاب المرآة.

- :func:`normlit_normals` نورمالات الوحدة.
- :func:`normlit_normal_pixels` بكسلات النورمال.
- :func:`normlit_relit_pixels` بكسلات المعاد إضاءته.
- :func:`normlit_normal_bytes` نورمال PNG الحقيقي.
- :func:`normlit_relit_bytes` معاد إضاءته PNG.
- :func:`normlit_spec_text` مواصفة JSON القانونية.
- :func:`normlit_measure` قياسات الاشتقاق والإضاءة.
- :func:`normlit_outputs` المخرجات وبصماتها.
- :func:`normlit_compile` تجميع العقد وحكمه.
- :func:`normlit_manifest_text` بيان العقد.
- :func:`normlit_export_json_text` تصدير JSON.
- :func:`normlit_export_csv_text` تصدير CSV.
- :func:`normlit_demo_bundle` حزمة العرض الواقعية.
البوابة ``normlit_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, stem,
heights, scale, strength, light, colours,
constraints, renderer, normlit_licence, account,
telemetry, api_key, remote_asset, measures,
outputs, compile_hash, rendered, status, accepted}
بتسع ضمانات. الإعفاءات بكود دقيق + سبب. الفحص
مربوط بمصنع ``gate_check_fn`` المشترك، ومساعد
البصمة مربوط بالمشترك. تحذير واحد خاص بالوردة:
سقف ظل معلن يتجاوز الظل المقاس بأكثر من خمس
نقاط مئوية يترك ظلًا مسموحًا بلا حاجة فتحذّر
(القلم لا تحذير عنده؛ موثّق، ولا يغيّر حقائق
الإثبات الجيدة/السيئة؛ سقف العرض 40 مقابل مقاس
39 فلا تحذير على الجيدة).

حد صريح: مضيفا JaySpiffy/GameAssetStudio
وxikhar/pixelcore (MIT كما دوّنهما القلم، عقد
فقط) ومولّداتهما وعيناتهما ورسمهما تبقى خارجًا؛
البوابة تشتق وترمّز وتضيء وتحكم هنا محليًا فقط،
ولا يُدّعى أن أي مضيف شُغّل.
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

CAPABILITY = "film.normlit"

NORMLIT_GUARANTEES = (
    ("normal", "each opaque pixel's unit normal is derived "
     "from the Sobel gradient of the declared heightfield, "
     "not painted or asserted"),
    ("encode", "the normal map uses tangent-space RGB: a "
     "flat surface sits near (128,128,255) and slopes lean "
     "the red/green channels toward their downhill side"),
    ("relight", "the relit sprite adds ambient, diffuse "
     "and specular terms from the declared light direction "
     "per pixel, using the same normals, alpha preserved"),
    ("flip", "mirroring the light across x swaps which "
     "slopes brighten: the changed-pixel set is measured "
     "and left/right slope mean brightness swaps sign"),
    ("limits", "declared limits are measured: opaque "
     "pixels at or above their floor, shadow share under "
     "its ceiling, height range at or above its floor"),
    ("deterministic", "rendering one heightfield twice "
     "yields byte-identical normal, relit and spec "
     "outputs"),
    ("licence", "contract MIT; no code or art bundled or "
     "copied"),
    ("local", "gradient, encoding, relighting and checks "
     "run locally; no account, telemetry or hosted "
     "generator"),
    ("ship", "normal map, relit sprite and spec shipped "
     "verbatim and hashed; hashes recompute from the real "
     "bytes"))
NORMLIT_STATUSES = ("completed", "failed")
NORMLIT_LOCAL = ("local", "mock", "living-pen",
                 "normlit-local", "browser-local")

_normlit_hash = _gate_hash


def _rgba(value, what):
    ok = (isinstance(value, (list, tuple)) and len(value) == 4
          and all(not isinstance(c, bool)
                  and isinstance(c, int) and 0 <= c <= 255
                  for c in value))
    if not ok:
        raise ValueError("%s %r; RGBA ints 0-255 only"
                         % (what, value))
    return tuple(value)


def _bounded(value, what, lo, hi):
    if (isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not lo <= value <= hi):
        raise ValueError("%s %r; number %s-%s only"
                         % (what, value, lo, hi))
    return float(value)


def _parse(bundle):
    """تحقق من الحزمة وتطبيعها لقاموس عمل واحد."""
    rows_in = bundle.get("heights") or []
    if (not rows_in or any(not isinstance(r, (list, tuple))
                           or not r for r in rows_in)):
        raise ValueError("heights must be non-empty rows")
    cols = len(rows_in[0])
    if any(len(r) != cols for r in rows_in):
        raise ValueError("height rows must all be %d cells"
                         % cols)
    grid = []
    for row in rows_in:
        clean = []
        for h in row:
            if (isinstance(h, bool) or not isinstance(h, int)
                    or h < 0 or h > 255):
                raise ValueError(
                    "height %r; int 0-255 only (0 = empty)"
                    % (h,))
            clean.append(h)
        grid.append(clean)
    if not any(h for row in grid for h in row):
        raise ValueError("at least one opaque pixel required")
    scale = bundle.get("scale")
    if (isinstance(scale, bool) or not isinstance(scale, int)
            or scale < 1 or scale > 16):
        raise ValueError("scale %r; int 1-16 only" % (scale,))
    strength = _bounded(bundle.get("strength"), "strength",
                        0.1, 8.0)
    light = bundle.get("light") or {}
    direction = light.get("direction")
    if (not isinstance(direction, (list, tuple))
            or len(direction) != 3):
        raise ValueError("light.direction must be [x, y, z]")
    vec = [_bounded(v, "light.direction", -1.0, 1.0)
           for v in direction]
    norm = math.sqrt(sum(v * v for v in vec))
    if norm < 0.1 or vec[2] <= 0:
        raise ValueError(
            "light.direction %r; non-trivial, z > 0 (light "
            "in front of the sprite)" % (direction,))
    colours_in = bundle.get("colours") or {}
    return {
        "grid": grid, "cols": cols, "rows": len(grid),
        "scale": scale, "strength": strength,
        "vec": [v / norm for v in vec],
        "ambient": _bounded(light.get("ambient"),
                            "light.ambient", 0.0, 1.0),
        "specular": _bounded(light.get("specular"),
                             "light.specular", 0.0, 1.0),
        "shininess": _bounded(light.get("shininess"),
                              "light.shininess", 1.0, 128.0),
        "colours": {k: _rgba(colours_in.get(k), k)
                    for k in ("base", "peak", "bg")}}


def _normals(spec):
    grid, cols, rows = spec["grid"], spec["cols"], spec["rows"]
    strength = spec["strength"]

    def sample(x, y):
        # الحواف تُثبّت لأقرب خلية داخلية (clamp).
        return grid[min(max(y, 0), rows - 1)][
            min(max(x, 0), cols - 1)] / 255.0

    out = {}
    for y in range(rows):
        for x in range(cols):
            if not grid[y][x]:
                continue
            # سوبل: عمود أيمن موزون ناقص عمود أيسر،
            # وصف سفلي موزون ناقص صف علوي.
            gx = (sample(x + 1, y - 1) + 2 * sample(x + 1, y)
                  + sample(x + 1, y + 1) - sample(x - 1, y - 1)
                  - 2 * sample(x - 1, y) - sample(x - 1, y + 1))
            gy = (sample(x - 1, y + 1) + 2 * sample(x, y + 1)
                  + sample(x + 1, y + 1) - sample(x - 1, y - 1)
                  - 2 * sample(x, y - 1) - sample(x + 1, y - 1))
            # محور y الصوري ينمو للأسفل، فالسطح الصاعد
            # نحو +y يميل نورماله نحو -y في الترميم
            # المعتمد هنا (إشارة gy كما هي).
            raw = (-gx * strength, gy * strength, 1.0)
            length = math.sqrt(raw[0] * raw[0]
                               + raw[1] * raw[1]
                               + raw[2] * raw[2])
            out[(x, y)] = tuple(c / length for c in raw)
    return out


def normlit_normals(bundle):
    """{(x, y): (nx, ny, nz)} نورمالات وحدة، للمعتم فقط."""
    return _normals(_parse(bundle))


def _encode(normal):
    return tuple(int(round((c * 0.5 + 0.5) * 255))
                 for c in normal)


def _ramp(spec, height):
    """لون الأساس مزيج base->peak بنسبة الارتفاع."""
    t = height / 255.0
    base, peak = spec["colours"]["base"], spec["colours"]["peak"]
    return tuple(int(round(base[i] + (peak[i] - base[i]) * t))
                 for i in range(3))


def _shade(spec, normal, height, vec=None):
    """(RGB مضاء، منتشر) لمحيط+منتشر+لمعان نصف-متجه."""
    if vec is None:
        vec = spec["vec"]
    diffuse = max(0.0, sum(n * l for n, l in zip(normal, vec)))
    # المشاهد ينظر للسبرايت مباشرة: نصف متجه بين
    # الضوء و(0,0,1).
    half = (vec[0], vec[1], vec[2] + 1.0)
    half_len = math.sqrt(half[0] * half[0] + half[1] * half[1]
                         + half[2] * half[2])
    ndh = max(0.0, (normal[0] * half[0] + normal[1] * half[1]
                    + normal[2] * half[2]) / half_len)
    glint = spec["specular"] * ndh ** spec["shininess"]
    base = _ramp(spec, height)
    ambient = spec["ambient"]
    rgb = tuple(min(255, int(round(
        base[i] * (ambient + (1.0 - ambient) * diffuse)
        + 255 * glint))) for i in range(3))
    return rgb, diffuse


def _canvas(spec, mode):
    scale = spec["scale"]
    bg = spec["colours"]["bg"]
    pixels = [[bg] * (spec["cols"] * scale)
              for _ in range(spec["rows"] * scale)]
    for (x, y), normal in _normals(spec).items():
        if mode == "normal":
            rgb = _encode(normal)
        else:
            rgb = _shade(spec, normal,
                         spec["grid"][y][x])[0]
        px = rgb + (255,)
        for py in range(scale):
            row = pixels[y * scale + py]
            for pxx in range(scale):
                row[x * scale + pxx] = px
    return pixels


def normlit_normal_pixels(bundle):
    """بكسلات خريطة النورمال فوق الخلفية، بمقياس معلن."""
    return _canvas(_parse(bundle), "normal")


def normlit_relit_pixels(bundle):
    """بكسلات السبرايت المعاد إضاءته فوق الخلفية."""
    return _canvas(_parse(bundle), "relit")


def _png(pixels):
    from PIL import Image
    img = Image.new("RGBA", (len(pixels[0]), len(pixels)))
    img.putdata([px for row in pixels for px in row])
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def normlit_normal_bytes(bundle):
    """خريطة نورمال PNG الحقيقية."""
    return _png(normlit_normal_pixels(bundle))


def normlit_relit_bytes(bundle):
    """سبرايت معاد إضاءته PNG الحقيقي."""
    return _png(normlit_relit_pixels(bundle))


def normlit_spec_text(bundle):
    """مواصفة JSON القانونية: ارتفاعات وضوء وألوان وحدود."""
    body = {key: bundle.get(key) for key in (
        "title", "heights", "scale", "strength", "light",
        "colours", "constraints")}
    return json.dumps(body, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def normlit_measure(bundle):
    """قياسات معادة من النورمالات والإضاءة الفعلية:
    معتم ومدى ارتفاع ومسطح ومنحدرات يسار/يمين ومضيء
    وظل وانقلاب مرآة ومتوسطا الجانبين وخطأ الوحدة."""
    spec = _parse(bundle)
    normals = _normals(spec)
    vec = spec["vec"]
    mirror = [-vec[0], vec[1], vec[2]]
    flat = left = right = bright = shadow = 0
    left_sum = right_sum = mirror_diff = 0
    unit_err = 0.0
    for (x, y), n in normals.items():
        unit_err = max(unit_err, abs(
            math.sqrt(sum(c * c for c in n)) - 1.0))
        enc = _encode(n)
        if abs(enc[0] - 128) <= 2 and abs(enc[1] - 128) <= 2:
            flat += 1
        height = spec["grid"][y][x]
        rgb, diffuse = _shade(spec, n, height)
        if sum(rgb) > sum(_ramp(spec, height)):
            bright += 1
        if diffuse < 0.25:
            shadow += 1
        if n[0] < -0.05:
            left += 1
            left_sum += sum(rgb)
        elif n[0] > 0.05:
            right += 1
            right_sum += sum(rgb)
        if _shade(spec, n, height, mirror)[0] != rgb:
            mirror_diff += 1
    heights = [h for row in spec["grid"] for h in row if h]
    opaque = len(normals)
    return {
        "cols": spec["cols"], "rows": spec["rows"],
        "scale": spec["scale"], "opaque": opaque,
        "empty": spec["cols"] * spec["rows"] - opaque,
        "height_min": min(heights),
        "height_max": max(heights),
        "height_range": max(heights) - min(heights),
        "flat_pixels": flat,
        "left_slopes": left, "right_slopes": right,
        "bright_pixels": bright,
        "shadow_pixels": shadow,
        "shadow_pct": int(round(100 * shadow / opaque)),
        "mirror_diff_pixels": mirror_diff,
        "left_mean": int(round(left_sum / left)) if left else 0,
        "right_mean": int(round(right_sum / right))
        if right else 0,
        "unit_err_milli": int(round(unit_err * 1000)),
        "img_w": spec["cols"] * spec["scale"],
        "img_h": spec["rows"] * spec["scale"]}


def normlit_outputs(bundle):
    """نورمال ومعاد إضاءته ومواصفة، بصمات معادة من
    البايتات والنصوص الحقيقية."""
    stem = bundle.get("stem") or "project"
    return {
        "normal": {"file": stem + "_normal.png",
                   "hash": _normlit_hash(
                       normlit_normal_bytes(bundle).hex())},
        "relit": {"file": stem + "_relit.png",
                  "hash": _normlit_hash(
                      normlit_relit_bytes(bundle).hex())},
        "spec": {"file": stem + "_spec.json",
                 "hash": _normlit_hash(
                     normlit_spec_text(bundle))}}


def normlit_compile(title, bundle):
    """تجميع العقد: معتم ومضيء وظل وانقلاب مرآة."""
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    m = normlit_measure(bundle)
    body = {"title": title, "opaque": m["opaque"],
            "bright_pixels": m["bright_pixels"],
            "shadow_pct": m["shadow_pct"],
            "mirror_diff_pixels": m["mirror_diff_pixels"],
            "outputs": {k: v["file"] for k, v in
                        normlit_outputs(bundle).items()}}
    body["compile_hash"] = _normlit_hash(body)
    return body


def _normlit_compile_bundle(b):
    return normlit_compile(b.get("title"), b)


def normlit_manifest_text(bundle):
    """بيان العقد: معتم ومضيء وظل وانقلاب ومخرجات."""
    compiled = _normlit_compile_bundle(bundle)
    outputs = normlit_outputs(bundle)
    lines = ["normlit %s" % compiled["title"],
             "opaque %d bright %d shadow_pct %d mirror_diff %d"
             % (compiled["opaque"], compiled["bright_pixels"],
                compiled["shadow_pct"],
                compiled["mirror_diff_pixels"])]
    for name in sorted(outputs):
        lines.append("%s %s %s" % (name, outputs[name]["file"],
                                   outputs[name]["hash"]))
    lines.append("compile %s" % compiled["compile_hash"])
    return "\n".join(lines) + "\n"


def normlit_export_json_text(bundle):
    """تصدير JSON للحزمة كما أُعطيت."""
    return json.dumps(bundle, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def normlit_export_csv_text(bundle):
    """تصدير CSV للقياسات المعادة."""
    m = normlit_measure(bundle)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["measure", "value"])
    for key in sorted(m):
        writer.writerow([key, m[key]])
    return buf.getvalue()


def _normlit_raw_findings(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message,
                         "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("normlit-invalid-input", "error",
            "normlit bundle must be a dict",
            "declare a normlit bundle", "local")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("normlit-board-undeclared", "error",
            "normlit name not declared",
            "declare board {name}", "local")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("normlit-licence", "error",
            "licence %r is not contract-only "
            "(JaySpiffy/GameAssetStudio and "
            "xikhar/pixelcore, MIT as Pen documented "
            "2026-12-13; normal-map lighting of a "
            "heightfield sprite; house pattern "
            "contract-only, host generators/art outside, "
            "no code or art copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied",
            "licence")
    try:
        spec = _parse(d)
        m = normlit_measure(d)
    except (ValueError, TypeError, IndexError,
            KeyError) as exc:
        add("normlit-normal", "error",
            "heightfield does not light: %s" % exc,
            "declare a heightfield normals can derive from",
            "normal")
        return findings, isinstance(d.get("rendered"), dict), \
            False, {}
    declared = d.get("measures") or {}
    for key in sorted(m):
        if declared.get(key) != m[key]:
            add("normlit-normal", "error",
                "measures declare %s=%r, sprite measures %r"
                % (key, declared.get(key), m[key]),
                "ship the recomputed measures", "normal")
    if m["unit_err_milli"] > 1:
        add("normlit-normal", "error",
            "normal length error %d milli; normals must "
            "be unit length" % m["unit_err_milli"],
            "normalise every derived normal", "normal")
    normals = _normals(spec)
    lean_ok = all(
        (_encode(n)[0] < 128) if n[0] < -0.05 else
        (_encode(n)[0] > 128) if n[0] > 0.05 else True
        for n in normals.values())
    flat_enc = _encode((0.0, 0.0, 1.0))
    if not m["left_slopes"] or not m["right_slopes"] \
            or not lean_ok \
            or abs(flat_enc[0] - 128) > 2 \
            or abs(flat_enc[1] - 128) > 2 \
            or flat_enc[2] != 255:
        add("normlit-encode", "error",
            "normal map does not encode its slopes: left=%d "
            "right=%d, a lit form needs both lean "
            "directions leaning their channels downhill "
            "and flat near (128,128,255)"
            % (m["left_slopes"], m["right_slopes"]),
            "encode tangent-space RGB from the normals",
            "encode")
    # الألفا والخلفية على الصورتين المصيّرتين فعلًا.
    alpha_ok = True
    for mode in ("normal", "relit"):
        pixels = _canvas(spec, mode)
        if len(pixels) != m["img_h"] \
                or len(pixels[0]) != m["img_w"]:
            alpha_ok = False
            break
        scale = spec["scale"]
        for y in range(spec["rows"]):
            for x in range(spec["cols"]):
                px = pixels[y * scale][x * scale]
                if spec["grid"][y][x]:
                    if px[3] != 255:
                        alpha_ok = False
                elif px != spec["colours"]["bg"]:
                    alpha_ok = False
    if not m["bright_pixels"] or not alpha_ok:
        add("normlit-relight", "error",
            "relight does nothing or breaks alpha: bright=%d, "
            "opaque alpha and background must be preserved"
            % m["bright_pixels"],
            "light from the normals, preserve alpha/bg",
            "relight")
    vec = spec["vec"]
    if vec[0] > 0.05 and m["right_mean"] <= m["left_mean"]:
        add("normlit-flip", "error",
            "light from +x but right slopes mean %d <= "
            "left %d; lighting is mirrored"
            % (m["right_mean"], m["left_mean"]),
            "let the light side win", "flip")
    if vec[0] < -0.05 and m["left_mean"] <= m["right_mean"]:
        add("normlit-flip", "error",
            "light from -x but left slopes mean %d <= "
            "right %d; lighting is mirrored"
            % (m["left_mean"], m["right_mean"]),
            "let the light side win", "flip")
    if not m["mirror_diff_pixels"]:
        add("normlit-flip", "error",
            "mirroring the light changes no pixel; normals "
            "are not driving the shading",
            "drive shading from the normals", "flip")
    limits = d.get("constraints") or {}
    floor = limits.get("min_opaque")
    if floor is None or m["opaque"] < int(floor):
        add("normlit-limits", "error",
            "opaque pixels %d, floor %r; the sprite is "
            "too sparse to light" % (m["opaque"], floor),
            "declare enough opaque pixels", "limits")
    cap = limits.get("max_shadow_pct")
    if cap is None or m["shadow_pct"] > int(cap):
        add("normlit-limits", "error",
            "shadow %d%%, ceiling %r; move the light or "
            "soften the form" % (m["shadow_pct"], cap),
            "move the light or soften the form", "limits")
    elif int(cap) > m["shadow_pct"] + 5:
        add("normlit-loose-shadow", "warning",
            "shadow ceiling %s%% allows far more shadow "
            "than measured (%d%%); a tight ceiling keeps "
            "the form lit" % (cap, m["shadow_pct"]),
            "declare a ceiling within five points of "
            "the measured shadow or accept the slack",
            "limits")
    hfloor = limits.get("min_height_range")
    if hfloor is None or m["height_range"] < int(hfloor):
        add("normlit-limits", "error",
            "height range %d, floor %r; the form is too "
            "flat to light" % (m["height_range"], hfloor),
            "give the heightfield real range", "limits")
    try:
        if normlit_normal_bytes(d) != normlit_normal_bytes(d) \
                or normlit_relit_bytes(d) \
                != normlit_relit_bytes(d) \
                or normlit_spec_text(d) != normlit_spec_text(d):
            add("normlit-deterministic", "error",
                "re-render differs; same heightfield must "
                "give same bytes",
                "make derivation and relighting "
                "deterministic", "deterministic")
    except (ValueError, TypeError, IndexError,
            KeyError) as exc:
        add("normlit-deterministic", "error",
            "sprite does not re-render: %s" % exc,
            "render normal and relit locally",
            "deterministic")
    normlit_licence = d.get("normlit_licence") or {}
    if normlit_licence.get("code") != "MIT":
        add("normlit-licence", "error",
            "normlit licence %r; contract is MIT"
            % (normlit_licence,),
            "declare the MIT contract", "licence")
    if normlit_licence.get("assets_bundled"):
        add("normlit-licence", "error",
            "code/art assets bundled; the gate carries "
            "the contract, not the art",
            "bundle no code or art", "licence")
    try:
        outputs = normlit_outputs(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("normlit-invalid-input", "error", str(exc),
            "declare a bundle outputs can hold", "ship")
        outputs = {}
    declared_out = d.get("outputs") or {}
    for kind in ("normal", "relit", "spec"):
        got = declared_out.get(kind) or {}
        want = outputs.get(kind) or {}
        if got.get("file") != want.get("file"):
            add("normlit-ship", "error",
                "%s output %r, gate writes %r"
                % (kind, got.get("file"), want.get("file")),
                "write normal, relit and spec", "ship")
        elif got.get("hash") != want.get("hash"):
            add("normlit-ship", "error",
                "%s hash does not recompute from the "
                "real bytes" % kind,
                "ship the recomputed output hashes", "ship")
    if d.get("renderer") not in NORMLIT_LOCAL:
        add("normlit-local", "error",
            "renderer %r is not local" % d.get("renderer"),
            "derive and relight locally", "local")
    for key in ("account", "telemetry", "api_key",
                "remote_asset"):
        if d.get(key):
            add("normlit-local", "error",
                "%s %r declared; local means local"
                % (key, d.get(key)),
                "drop account, telemetry and remote assets",
                "local")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        compiled = _normlit_compile_bundle(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("normlit-invalid-input", "error", str(exc),
            "declare a bundle the compiler can hold", "ship")
        compiled = None
    if compiled is not None:
        facts = {"opaque": compiled["opaque"],
                 "bright_pixels": compiled["bright_pixels"],
                 "shadow_pct": compiled["shadow_pct"],
                 "mirror_diff_pixels":
                     compiled["mirror_diff_pixels"],
                 "compile_hash": compiled["compile_hash"],
                 "normlit_ready": not any(
                     f["severity"] == "error"
                     for f in findings)}
        if d.get("compile_hash") is not None \
                and compiled["compile_hash"] \
                != d["compile_hash"]:
            add("normlit-ship", "error",
                "compile hash does not recompute",
                "ship the recomputed compile", "ship")
            facts["normlit_ready"] = False
        if complete:
            if rendered != compiled:
                add("normlit-rendered-mismatch", "error",
                    "rendered normlit compile differs from "
                    "normlit_compile output",
                    "ship normlit_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in NORMLIT_STATUSES:
        add("normlit-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "ship")
    elif status == "failed":
        add("normlit-output-failed", "error",
            "normlit marked failed",
            "recompile the sprite; do not ship", "ship")
    return findings, complete, verified, facts


def _normlit_evaluate(d):
    raw, complete, verified, facts = \
        _normlit_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "normlit-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without "
                            "a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "normlit-accept-unknown-code",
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


def _normlit_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("normlit bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "stem", "heights",
            "scale", "strength", "light", "colours",
            "constraints", "renderer", "normlit_licence",
            "account", "telemetry", "api_key",
            "remote_asset", "measures", "outputs",
            "compile_hash")}
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def normlit_plan(d):
    """تخطّط بوابة normlit: board/licence/title/stem/
    heights/scale/strength/light/colours/constraints/
    renderer/normlit_licence + rendered/status/accepted.
    الجاهزية تحتاج صفر أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("normlit", _normlit_normalise,
                      _normlit_evaluate, d)


normlit_check = _gate_check_fn(
    "normlit", "a", _normlit_evaluate,
    "normlit_coverage",
    doc="تتحقق من قاموس :func:`normlit_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


normlit_report = _gate_report_fn(
    "normlit", normlit_check,
    doc="نتيجة البوابة + عدّات لكل كود.")


def normlit_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة
    normlit الخاصة (الكود ثم الشدة بين قوسين)."""
    result = normlit_check(plan)
    lines = ["normlit: %d error(s), %d warning(s), "
             "normlit_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["normlit_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"],
                                     f["severity"],
                                     f["message"]))
    return "\n".join(lines)


def normlit_coverage():
    """ضمانات normlit التسع، كلها مفروضة، مع تغطية
    خط صادقة: الوردة البيضاء تعيد الحساب بنفسها
    (نورمال وحدة كل بكسل معتم مشتق من تدرّج سوبل
    لحقل الارتفاع المعلن لا مرسوم ولا مدّعى، خريطة
    النورمال بفضاء المماس RGB والسطح المسطح قرب
    (128,128,255) والمنحدرات تميل قناتي الأحمر
    والأخضر نحو جانبها المنحدر، السبرايت المعاد
    إضاءته محيط ومنتشر ولمعان من اتجاه الضوء المعلن
    بكسلًا ببكسل من النورمالات نفسها والألفا محفوظة،
    مرآة الضوء عبر x تبدّل أي المنحدرات تضيء
    ومجموعة البكسلات المتغيرة مقاسة ومتوسطا سطوع
    منحدرات اليسار واليمين يتبادلان الإشارة،
    الحدود المعلنة مقاسة والمعتم عند أرضيته أو
    فوقها وحصة الظل تحت سقفها ومدى الارتفاع عند
    أرضيته أو فوقه، تصيير حقل الارتفاع نفسه مرتين
    يعطي نورمالًا ومعاد إضاءته ومواصفة مطابقة
    بايتًا، عقد MIT ولا كود ولا رسم مدمج أو منسوخ،
    التدرج والترميز وإعادة الإضاءة والفحوص محليًا
    وبلا حساب ولا قياس ولا مولّد مستضاف، خريطة
    النورمال والسبرايت المعاد إضاءته والمواصفة
    تُشحن حرفيًا مبصومة والبصمات تعاد من البايتات
    الحقيقية)؛ مولّدات المضيفين ورسمهما
    (JaySpiffy/GameAssetStudio وxikhar/pixelcore،
    MIT كما دوّنهما القلم، عقد فقط) تبقى خارجًا."""
    return _gate_coverage(NORMLIT_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in NORMLIT_GUARANTEES])


def _handler(payload):
    """حكم film.normlit على حزمة معلنة.

    بحمولة فيها title وheights بلا rendered يُجمَّع
    العقد هنا أولًا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")؛ حزمة
    داخل مفتاح bundle تُفك أولًا."""
    if not isinstance(payload, dict):
        raise ValueError("normlit needs a dict payload")
    bundle = dict(payload.get("bundle") or payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("heights") is None:
            raise ValueError(
                "normlit needs rendered, or title+heights")
        bundle["rendered"] = _normlit_compile_bundle(bundle)
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = normlit_report(normlit_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة خريطة نورمال وإعادة إضاءة سبرايت من حقل ارتفاع: نورمال وحدة كل بكسل معتم مشتق من تدرّج سوبل لحقل الارتفاع المعلن لا مرسوم ولا مدّعى، وخريطة النورمال بفضاء المماس RGB والسطح المسطح قرب (128,128,255) والمنحدرات تميل قناتي الأحمر والأخضر نحو جانبها المنحدر، والسبرايت المعاد إضاءته محيط ومنتشر ولمعان من اتجاه الضوء المعلن بكسلًا ببكسل من النورمالات نفسها والألفا محفوظة، ومرآة الضوء عبر x تبدّل أي المنحدرات تضيء ومجموعة البكسلات المتغيرة مقاسة ومتوسطا سطوع منحدرات اليسار واليمين يتبادلان الإشارة، والحدود المعلنة مقاسة والمعتم عند أرضيته أو فوقها وحصة الظل تحت سقفها ومدى الارتفاع عند أرضيته أو فوقه، وتصيير حقل الارتفاع نفسه مرتين يعطي نورمالًا ومعاد إضاءته ومواصفة مطابقة بايتًا، وعقد MIT ولا كود ولا رسم مدمج أو منسوخ، والتدرج والترميز وإعادة الإضاءة والفحوص محليًا وبلا حساب ولا قياس عن بُعد ولا مولّد مستضاف، وخريطة النورمال والسبرايت المعاد إضاءته والمواصفة تُشحن حرفيًا مبصومة والبصمات تعاد من البايتات الحقيقية وبيان وتصدير JSON وCSV قبل الشحن (normlit normal map heightfield Sobel tangent relight sprite diffuse specular shadow mirror light)',
        'board{name}, licence, title, stem, heights, scale, strength, light, colours, constraints, renderer, normlit_licence, account, telemetry, api_key, remote_asset, measures, outputs, compile_hash, rendered? | title+heights, accepted?'),
}


def normlit_demo_bundle():
    # قبة بضلع: سقوط شعاعي زائد عمود مرتفع، فتميل
    # المنحدرات لكل جهة وللضوء ما يثبته.
    cols, rows = 28, 20
    heights = []
    for y in range(rows):
        row = []
        for x in range(cols):
            dx = (x - (cols - 1) / 2) / (cols / 2)
            dy = (y - (rows - 1) / 2) / (rows / 2)
            r2 = dx * dx + dy * dy
            if r2 >= 1.0:
                row.append(0)
                continue
            dome = (1.0 - r2) ** 0.5
            ridge = max(0.0, 1.0 - abs(dx) * 4) * 0.35
            row.append(max(1, int(round(
                255 * min(1.0, dome * 0.8 + ridge)))))
        heights.append(row)
    bundle = {
        "board": {"name": "normlit-dome-ridge-demo"},
        "licence": "contract-only",
        "title": "normlit-dome-ridge-demo",
        "stem": "normlit/dome-ridge",
        "heights": heights, "scale": 6, "strength": 2.2,
        "light": {"direction": [0.55, -0.45, 0.7],
                  "ambient": 0.28, "specular": 0.45,
                  "shininess": 24},
        "colours": {"base": [96, 64, 128, 255],
                    "peak": [232, 196, 120, 255],
                    "bg": [24, 24, 36, 255]},
        "constraints": {"min_opaque": 200,
                        "max_shadow_pct": 40,
                        "min_height_range": 120},
        "renderer": "normlit-local",
        "normlit_licence": {"code": "MIT",
                            "assets_bundled": False},
        "account": None, "telemetry": None,
        "api_key": None, "remote_asset": None}
    bundle["measures"] = normlit_measure(bundle)
    bundle["outputs"] = normlit_outputs(bundle)
    compiled = _normlit_compile_bundle(bundle)
    bundle["compile_hash"] = compiled["compile_hash"]
    bundle["rendered"] = compiled
    return bundle
