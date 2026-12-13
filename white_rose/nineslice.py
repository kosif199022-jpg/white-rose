"""
بوابة تصيير تساعي الشرائح للرموز
(film.nineslice).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
دلتا القلم الحي ``be64b18``: دالتا
``nine_slice_plan`` و``nine_slice_render`` في
``film_character.py`` وقسم 9-slice في العرض
وتقريره واختباراته. المضيف كما دوّنه القلم:
دراسة AniCraft، رخصة MIT OR Apache-2.0 — عقد
فقط، لا كود ولا رسم منسوخ عدا بيانات الإثبات
الاصطناعية نفسها (لوحة 90x60 بهوامش 12 وثلاثة
أحجام) التي هي العقد. البوابة تصيّر فعلًا:
الرمز يُبنى من مستطيلات ملوّنة معلنة قابلة
JSON، ويُقسّم تسع مناطق (أربعة أركان وأربع
حواف ومركز)، فالأركان تهبط مطابقة بكسلًا،
والحواف تتمدد على محور واحد، والمركز على
المحورين، بأقرب جار، وبلا numpy — stdlib
وPIL فقط كما في وحدات الوردة الحديثة. حجم
الهدف المساوي للمصدر يعيد الرمز حرفيًا، وهدف
أصغر من الهوامش يسحق الأركان فيُرفض بخطأ
أبدًا لا سحق صامت. حقل رخصة الكود في الحزمة
يُحمل باسم ``nineslice_licence`` لأن
``licence`` في نمط الوردة هو عقد النقل نفسه.

الفرق عن القدرات القريبة (تحقّق من
capabilities.json: لا مكافئ nine-slice مسجّل):
``film.atlaspack`` يحزم إطارات في أطلس،
و``film.pixforge`` يولّد سبرايتات من وصفات،
و``film.onianvil`` يحذف تكرار الأطلس وشرائحه
بيانات استيراد، و``film.tooncraft`` رموز
وعظام؛ nineslice وحدها تمدد رمزًا واحدًا
بهوامش معلنة إلى أحجام هدف مع أركان ثابتة
مقاسة بكسلًا.

- :func:`nineslice_plan` مناطق التسع شرائح.
- :func:`nineslice_sprite_pixels` بكسلات الرمز.
- :func:`nineslice_render_pixels` تصيير حجم واحد.
- :func:`nineslice_sheet_pixels` بكسلات الورقة.
- :func:`nineslice_sheet_bytes` ورقة PNG الحقيقية.
- :func:`nineslice_spec_text` مواصفة JSON القانونية.
- :func:`nineslice_measure` قياسات الأركان والتمدد.
- :func:`nineslice_outputs` المخرجات وبصماتها.
- :func:`nineslice_compile` تجميع العقد وحكمه.
- :func:`nineslice_manifest_text` بيان العقد.
- :func:`nineslice_export_json_text` تصدير JSON.
- :func:`nineslice_export_csv_text` تصدير CSV.
- :func:`nineslice_demo_bundle` حزمة العرض الواقعية.
البوابة ``nineslice_gate_plan/check/report/text/
coverage`` تحكم على الحزمة {board, licence,
title, stem, sprite, margins, sizes, bg,
constraints, renderer, nineslice_licence,
account, telemetry, api_key, remote_asset,
measures, outputs, compile_hash, rendered,
status, accepted} بإحدى عشرة ضمانة (اسم خطة
البوابة ``nineslice_gate_plan`` لأن
``nineslice_plan`` هي خطة المناطق الهندسية
نفسها كما في القلم). الإعفاءات بكود دقيق +
سبب. الفحص مربوط بمصنع ``gate_check_fn``
المشترك، ومساعد البصمة مربوط بالمشترك.
تحذير واحد خاص بالوردة: سقف تمدد مركز معلن
أكبر من أربعة أضعاف (400 بوحدة x100) يسمح
ببكسلة مرئية في المركز فتحذّر (القلم لا
تحذير عنده؛ موثّق، ولا يغيّر حقائق الإثبات
الجيدة/السيئة).

حد صريح: مضيف AniCraft (MIT OR Apache-2.0
كما دوّنها القلم، عقد فقط) ومحرره وعيناته
ورسمه تبقى خارجًا؛ البوابة تخطط وتصيّر
وتقيس وتحكم هنا محليًا فقط، ولا يُدّعى أن
المضيف شُغّل.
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

CAPABILITY = "film.nineslice"

NINESLICE_GUARANTEES = (
    ("plan", "the plan splits source and destination "
     "into nine regions: four corners, four edges and "
     "one centre, tiling both boxes exactly"),
    ("corners", "rendered corners are pixel-identical "
     "to the source corners at every declared size, "
     "measured block by block"),
    ("stretch", "edges stretch on one axis only and "
     "the centre on both, nearest-neighbour, measured "
     "against the source mapping"),
    ("identity", "rendering at the source size returns "
     "the sprite unchanged, pixel for pixel"),
    ("crush", "a destination smaller than the margins "
     "would crush the corners and is refused with an "
     "error, never a silent squash"),
    ("measure", "corner identity, edge and centre "
     "stretch, identity, crush refusal and centre "
     "scales are measured from the real renders, not "
     "declared"),
    ("limits", "declared limits are measured: sizes at "
     "or above their floor, centre scale at or under "
     "its ceiling"),
    ("deterministic", "rendering the same bundle twice "
     "gives byte-identical sheet and spec outputs"),
    ("licence", "contract MIT OR Apache-2.0; no code "
     "or art bundled or copied"),
    ("local", "planning, rendering and checks run "
     "locally; no account, telemetry or hosted editor"),
    ("ship", "sheet and spec shipped verbatim and "
     "hashed; hashes recompute from the real bytes"))
NINESLICE_STATUSES = ("completed", "failed")
NINESLICE_LOCAL = ("local", "mock", "living-pen",
                   "nineslice-local", "browser-local")

_nineslice_hash = _gate_hash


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
        raise ValueError("%s %r; int %s-%s only"
                         % (what, value, lo, hi))
    return value


def _pair(value, what, lo=1, hi=4096):
    if not isinstance(value, (list, tuple)) \
            or len(value) != 2:
        raise ValueError("%s %r; [w, h] only" % (what, value))
    return (_int(value[0], what + ".w", lo, hi),
            _int(value[1], what + ".h", lo, hi))


def nineslice_plan(src, margins, dst):
    """مناطق التسع شرائح: أركان ثابتة الحجم، حواف
    تتمدد على محور، مركز على المحورين. الهوامش
    تترك مركز مصدر موجبًا وتدخل في الهدف، وهدف
    أصغر منها يسحق الأركان فيُرفض."""
    sw, sh = _pair(src, "src")
    dw, dh = _pair(dst, "dst", lo=-4096)
    if not isinstance(margins, (list, tuple)) \
            or len(margins) != 4:
        raise ValueError("margins %r; [l, t, r, b] only"
                         % (margins,))
    left, top, right, bottom = (
        _int(m, "margin", 0, 4096) for m in margins)
    if dw <= 0 or dh <= 0:
        raise ValueError("sizes must be > 0; destination "
                         "%r would crush corners" % (dst,))
    if left + right >= sw or top + bottom >= sh:
        raise ValueError("margins must leave a positive "
                         "source centre")
    if left + right > dw or top + bottom > dh:
        raise ValueError("destination smaller than "
                         "margins would crush corners")
    xs_src = [(0, left), (left, sw - right), (sw - right, sw)]
    ys_src = [(0, top), (top, sh - bottom), (sh - bottom, sh)]
    xs_dst = [(0, left), (left, dw - right), (dw - right, dw)]
    ys_dst = [(0, top), (top, dh - bottom), (dh - bottom, dh)]
    kinds = (("corner", "edge", "corner"),
             ("edge", "centre", "edge"),
             ("corner", "edge", "corner"))
    regions = []
    for row in range(3):
        for col in range(3):
            regions.append({
                "kind": kinds[row][col],
                "row": row, "col": col,
                "src": [xs_src[col][0], ys_src[row][0],
                        xs_src[col][1], ys_src[row][1]],
                "dst": [xs_dst[col][0], ys_dst[row][0],
                        xs_dst[col][1], ys_dst[row][1]]})
    return {"regions": regions, "src": [sw, sh],
            "dst": [dw, dh],
            "margins": [left, top, right, bottom],
            "centre_scale": [
                (dw - left - right) / (sw - left - right),
                (dh - top - bottom) / (sh - top - bottom)]}


def _spec(bundle):
    """تحليل الحزمة والتحقق منها: رمز مستطيلات
    وهوامش وأحجام هدف وخلفية ورقة. كل حجم يمر
    بخطة المناطق، فالسحق يُرفض هنا."""
    if not isinstance(bundle, dict):
        raise ValueError("nineslice bundle must be a dict")
    sprite = bundle.get("sprite") or {}
    w = _int(sprite.get("w"), "sprite.w", 3, 1024)
    h = _int(sprite.get("h"), "sprite.h", 3, 1024)
    fill = _colour(sprite.get("fill"), "sprite.fill")
    rects = sprite.get("rects") or []
    if not 1 <= len(rects) <= 256:
        raise ValueError("rects %d; 1-256 only" % len(rects))
    parsed_rects = []
    for rect in rects:
        x = _int(rect.get("x"), "rect.x", 0, w - 1)
        y = _int(rect.get("y"), "rect.y", 0, h - 1)
        rw = _int(rect.get("w"), "rect.w", 1, w - x)
        rh = _int(rect.get("h"), "rect.h", 1, h - y)
        parsed_rects.append(
            (x, y, rw, rh,
             _colour(rect.get("colour"), "rect.colour")))
    margins = bundle.get("margins")
    sizes = bundle.get("sizes") or []
    if not 1 <= len(sizes) <= 32:
        raise ValueError("sizes %d; 1-32 only" % len(sizes))
    parsed_sizes = []
    for size in sizes:
        pair = _pair(size, "size", lo=-4096)
        # الخطة ترفض السحق والهوامش الباطلة معًا.
        nineslice_plan((w, h), margins, pair)
        parsed_sizes.append(pair)
    if len(set(parsed_sizes)) != len(parsed_sizes):
        raise ValueError("sizes must be distinct")
    bg = _colour(bundle.get("bg"), "bg")
    return (w, h, fill, parsed_rects,
            tuple(margins), parsed_sizes, bg)


def _sprite_pixels(spec):
    w, h, fill, rects = spec[0], spec[1], spec[2], spec[3]
    pixels = [[fill] * w for _ in range(h)]
    for x, y, rw, rh, colour in rects:
        for py in range(y, y + rh):
            pixels[py][x:x + rw] = [colour] * rw
    return pixels


def nineslice_sprite_pixels(bundle):
    """بكسلات الرمز مبنية من تعبئته ومستطيلاته
    المعلنة."""
    return _sprite_pixels(_spec(bundle))


def _render(spec, dst):
    sprite = _sprite_pixels(spec)
    plan = nineslice_plan((spec[0], spec[1]), spec[4], dst)
    dw, dh = plan["dst"]
    out = [[(0, 0, 0, 0)] * dw for _ in range(dh)]
    for region in plan["regions"]:
        sx0, sy0, sx1, sy1 = region["src"]
        dx0, dy0, dx1, dy1 = region["dst"]
        if dx1 <= dx0 or dy1 <= dy0:
            continue
        if sx1 <= sx0 or sy1 <= sy0:
            raise ValueError("empty source region %r"
                             % (region,))
        for dy in range(dy0, dy1):
            sy = sy0 + (dy - dy0) * (sy1 - sy0) // (dy1 - dy0)
            row = out[dy]
            src_row = sprite[sy]
            for dx in range(dx0, dx1):
                sx = sx0 + (dx - dx0) * (sx1 - sx0) \
                    // (dx1 - dx0)
                row[dx] = src_row[sx]
    return out


def nineslice_render_pixels(bundle, size):
    """بكسلات الرمز مصيّرًا تساعي الشرائح عند حجم
    هدف واحد [w, h]؛ السحق يرفع ValueError."""
    return _render(_spec(bundle), _pair(size, "size",
                                        lo=-4096))


def nineslice_sheet_pixels(bundle):
    """الورقة كلها: الرمز مصيّرًا بالأحجام المعلنة
    جنبًا إلى جنب بفجوة 4 بكسلات فوق الخلفية،
    محاذى من الأعلى."""
    spec = _spec(bundle)
    sizes, bg = spec[5], spec[6]
    gap = 4
    width = sum(s[0] for s in sizes) \
        + (len(sizes) - 1) * gap
    height = max(s[1] for s in sizes)
    pixels = [[bg] * width for _ in range(height)]
    ox = 0
    for size in sizes:
        tile = _render(spec, size)
        for y in range(size[1]):
            pixels[y][ox:ox + size[0]] = tile[y]
        ox += size[0] + gap
    return pixels


def _png(pixels):
    from PIL import Image
    img = Image.new("RGBA", (len(pixels[0]), len(pixels)))
    img.putdata([px for row in pixels for px in row])
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def nineslice_sheet_bytes(bundle):
    """ورقة PNG الحقيقية."""
    return _png(nineslice_sheet_pixels(bundle))


def nineslice_spec_text(bundle):
    """مواصفة JSON القانونية: رمز وهوامش وأحجام
    وخلفية وحدود."""
    body = {key: bundle.get(key) for key in (
        "title", "sprite", "margins", "sizes", "bg",
        "constraints")}
    return json.dumps(body, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def _block(pixels, box):
    x0, y0, x1, y1 = box
    return [row[x0:x1] for row in pixels[y0:y1]]


def nineslice_measure(bundle):
    """قياسات معادة من التصييرات الحقيقية: أركان
    مطابقة، حواف ومركز ممدودان كما الخطة، هوية
    حجم المصدر، رفض السحق، ومقاييس المركز."""
    spec = _spec(bundle)
    w, h, margins, sizes = spec[0], spec[1], spec[4], spec[5]
    sprite = _sprite_pixels(spec)
    corners_ok = edges_ok = centre_ok = 1
    scales = []
    for size in sizes:
        plan = nineslice_plan((w, h), margins, size)
        scales.extend(plan["centre_scale"])
        rendered = _render(spec, size)
        for region in plan["regions"]:
            sx0, sy0, sx1, sy1 = region["src"]
            dx0, dy0, dx1, dy1 = region["dst"]
            if region["kind"] == "corner":
                if _block(rendered, region["dst"]) \
                        != _block(sprite, region["src"]):
                    corners_ok = 0
                continue
            # الحافة تتمدد على محور واحد فقط: بُعدها
            # الثابت يساوي بُعد المصدر، والمركز على
            # المحورين؛ والبكسلات تتبع خريطة أقرب جار.
            if region["kind"] == "edge":
                if region["row"] != 1 and dy1 - dy0 != sy1 - sy0:
                    edges_ok = 0
                if region["col"] != 1 and dx1 - dx0 != sx1 - sx0:
                    edges_ok = 0
            for dy in range(dy0, dy1):
                sy = sy0 + (dy - dy0) * (sy1 - sy0) \
                    // max(1, dy1 - dy0)
                for dx in range(dx0, dx1):
                    sx = sx0 + (dx - dx0) * (sx1 - sx0) \
                        // max(1, dx1 - dx0)
                    if rendered[dy][dx] != sprite[sy][sx]:
                        if region["kind"] == "edge":
                            edges_ok = 0
                        else:
                            centre_ok = 0
    identity_ok = int(_render(spec, (w, h)) == sprite)
    crush_refused = 1
    for probe in ((margins[0] + margins[2] - 1, h),
                  (w, margins[1] + margins[3] - 1)):
        try:
            nineslice_plan((w, h), margins, probe)
            crush_refused = 0
        except ValueError:
            pass
    sheet = nineslice_sheet_pixels(bundle)
    return {
        "src_w": w, "src_h": h,
        "rects": len(spec[3]), "sizes": len(sizes),
        "regions": 9,
        "corners_identical": corners_ok,
        "edges_ok": edges_ok, "centre_ok": centre_ok,
        "identity_ok": identity_ok,
        "crush_refused": crush_refused,
        "centre_scale_min_x100":
            int(round(min(scales) * 100)),
        "centre_scale_max_x100":
            int(round(max(scales) * 100)),
        "rendered_pixels": sum(s[0] * s[1] for s in sizes),
        "colours": len({px for row in sheet for px in row}),
        "sheet_w": len(sheet[0]), "sheet_h": len(sheet)}


def nineslice_outputs(bundle):
    """ورقة ومواصفة، بصمات معادة من البايتات
    والنصوص الحقيقية."""
    stem = bundle.get("stem") or "project"
    return {
        "sheet": {"file": stem + "_sheet.png",
                  "hash": _nineslice_hash(
                      nineslice_sheet_bytes(bundle).hex())},
        "spec": {"file": stem + "_spec.json",
                 "hash": _nineslice_hash(
                     nineslice_spec_text(bundle))}}


def nineslice_compile(title, bundle):
    """تجميع العقد: أحجام وأركان ومقياس مركز."""
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    m = nineslice_measure(bundle)
    body = {"title": title, "sizes": m["sizes"],
            "corners_identical": m["corners_identical"],
            "centre_scale_max_x100":
                m["centre_scale_max_x100"],
            "outputs": {k: v["file"] for k, v in
                        nineslice_outputs(bundle).items()}}
    body["compile_hash"] = _nineslice_hash(body)
    return body


def _nineslice_compile_bundle(b):
    return nineslice_compile(b.get("title"), b)


def nineslice_manifest_text(bundle):
    """بيان العقد: أحجام وأركان ومقياس ومخرجات."""
    compiled = _nineslice_compile_bundle(bundle)
    outputs = nineslice_outputs(bundle)
    lines = ["nineslice %s" % compiled["title"],
             "sizes %d corners_identical %d "
             "centre_scale_max_x100 %d"
             % (compiled["sizes"],
                compiled["corners_identical"],
                compiled["centre_scale_max_x100"])]
    for name in sorted(outputs):
        lines.append("%s %s %s" % (name, outputs[name]["file"],
                                   outputs[name]["hash"]))
    lines.append("compile %s" % compiled["compile_hash"])
    return "\n".join(lines) + "\n"


def nineslice_export_json_text(bundle):
    """تصدير JSON للحزمة كما أُعطيت."""
    return json.dumps(bundle, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def nineslice_export_csv_text(bundle):
    """تصدير CSV للقياسات المعادة."""
    m = nineslice_measure(bundle)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["measure", "value"])
    for key in sorted(m):
        writer.writerow([key, m[key]])
    return buf.getvalue()


def _nineslice_raw_findings(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message,
                         "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("nineslice-invalid-input", "error",
            "nineslice bundle must be a dict",
            "declare a nineslice bundle", "local")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("nineslice-board-undeclared", "error",
            "nineslice name not declared",
            "declare board {name}", "local")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("nineslice-licence", "error",
            "licence %r is not contract-only "
            "(AniCraft study as Pen documented in delta "
            "be64b18, MIT OR Apache-2.0; 9-slice scaling "
            "for symbols; house pattern contract-only, "
            "host editor outside, no code or art copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied",
            "licence")
    try:
        m = nineslice_measure(d)
        spec = _spec(d)
    except (ValueError, TypeError, IndexError,
            KeyError, AttributeError) as exc:
        if "crush" in str(exc):
            add("nineslice-crush", "error",
                "declared size crushes the corners: %s"
                % exc,
                "declare sizes at or above the margins",
                "crush")
        else:
            add("nineslice-plan", "error",
                "symbol does not slice: %s" % exc,
                "declare a sprite, margins and sizes "
                "the plan can hold", "plan")
        return findings, isinstance(d.get("rendered"), dict), \
            False, {}
    declared = d.get("measures") or {}
    for key in sorted(m):
        if declared.get(key) != m[key]:
            add("nineslice-measure", "error",
                "measures declare %s=%r, renders measure %r"
                % (key, declared.get(key), m[key]),
                "ship the recomputed measures", "measure")
    # خطة المناطق مقاسة: تسع مناطق 4/4/1 تبلّط
    # المصدر والهدف بلا فجوة ولا تراكب.
    try:
        plan_ok = True
        for size in spec[5]:
            plan = nineslice_plan(
                (spec[0], spec[1]), spec[4], size)
            regions = plan["regions"]
            kinds = [r["kind"] for r in regions]
            if len(regions) != 9 \
                    or kinds.count("corner") != 4 \
                    or kinds.count("edge") != 4 \
                    or kinds.count("centre") != 1:
                plan_ok = False
            for box, total in (("src", spec[0] * spec[1]),
                               ("dst", size[0] * size[1])):
                area = sum((r[box][2] - r[box][0])
                           * (r[box][3] - r[box][1])
                           for r in regions)
                if area != total:
                    plan_ok = False
    except (ValueError, TypeError, IndexError,
            KeyError) as exc:
        plan_ok = False
        add("nineslice-plan", "error",
            "region plan fails: %s" % exc,
            "split into nine tiling regions", "plan")
    if not plan_ok and not any(
            f["code"] == "nineslice-plan" for f in findings):
        add("nineslice-plan", "error",
            "regions are not four corners, four edges "
            "and one centre tiling source and "
            "destination exactly",
            "split into nine tiling regions", "plan")
    if not m["corners_identical"]:
        add("nineslice-corners", "error",
            "a rendered corner differs from the source "
            "corner; corners must land pixel-identical "
            "at every size",
            "keep corner regions unscaled", "corners")
    if not m["edges_ok"] or not m["centre_ok"]:
        add("nineslice-stretch", "error",
            "edges or centre do not stretch as planned "
            "(edges_ok=%r centre_ok=%r); edges stretch "
            "on one axis, the centre on both"
            % (m["edges_ok"], m["centre_ok"]),
            "resample each region nearest-neighbour "
            "from its source box", "stretch")
    if not m["identity_ok"]:
        add("nineslice-identity", "error",
            "rendering at the source size changes the "
            "sprite; identity must return it unchanged",
            "make dst == src pixel-identical", "identity")
    if not m["crush_refused"]:
        add("nineslice-crush", "error",
            "a destination smaller than the margins is "
            "accepted; crushing corners must be refused",
            "refuse destinations under the margins",
            "crush")
    limits = d.get("constraints") or {}
    floor = limits.get("min_sizes")
    if floor is None or m["sizes"] < int(floor):
        add("nineslice-limits", "error",
            "sizes %d, floor %r; the symbol is shown "
            "at too few sizes" % (m["sizes"], floor),
            "render at more declared sizes", "limits")
    cap = limits.get("max_centre_scale_x100")
    if cap is None or m["centre_scale_max_x100"] > int(cap):
        add("nineslice-limits", "error",
            "centre scale %d (x100), ceiling %r; the "
            "centre is stretched past its limit"
            % (m["centre_scale_max_x100"], cap),
            "declare a ceiling the renders meet or "
            "smaller sizes", "limits")
    elif int(cap) > 400:
        add("nineslice-loose-scale", "warning",
            "centre-scale ceiling %s (x100) allows over "
            "4x centre stretch (%d measured); a tight "
            "ceiling keeps the centre crisp"
            % (cap, m["centre_scale_max_x100"]),
            "declare a centre-scale ceiling at or "
            "under 400 or accept the slack", "limits")
    try:
        if nineslice_sheet_bytes(d) \
                != nineslice_sheet_bytes(d) \
                or nineslice_spec_text(d) \
                != nineslice_spec_text(d):
            add("nineslice-deterministic", "error",
                "re-rendering differs; same bundle must "
                "give same bytes",
                "make planning and rendering deterministic",
                "deterministic")
    except (ValueError, TypeError, IndexError,
            KeyError) as exc:
        add("nineslice-deterministic", "error",
            "bundle does not re-render: %s" % exc,
            "plan and render locally", "deterministic")
    nineslice_licence = d.get("nineslice_licence") or {}
    if nineslice_licence.get("code") \
            != "MIT OR Apache-2.0":
        add("nineslice-licence", "error",
            "nineslice licence %r; contract is MIT OR "
            "Apache-2.0" % (nineslice_licence,),
            "declare the MIT OR Apache-2.0 contract",
            "licence")
    if nineslice_licence.get("assets_bundled"):
        add("nineslice-licence", "error",
            "code/art assets bundled; the gate carries "
            "the contract, not the art",
            "bundle no code or art", "licence")
    try:
        outputs = nineslice_outputs(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("nineslice-invalid-input", "error", str(exc),
            "declare a bundle outputs can hold", "ship")
        outputs = {}
    declared_out = d.get("outputs") or {}
    for kind in ("sheet", "spec"):
        got = declared_out.get(kind) or {}
        want = outputs.get(kind) or {}
        if got.get("file") != want.get("file"):
            add("nineslice-ship", "error",
                "%s output %r, gate writes %r"
                % (kind, got.get("file"), want.get("file")),
                "write sheet and spec", "ship")
        elif got.get("hash") != want.get("hash"):
            add("nineslice-ship", "error",
                "%s hash does not recompute from the "
                "real bytes" % kind,
                "ship the recomputed output hashes", "ship")
    if d.get("renderer") not in NINESLICE_LOCAL:
        add("nineslice-local", "error",
            "renderer %r is not local" % d.get("renderer"),
            "plan and render locally", "local")
    for key in ("account", "telemetry", "api_key",
                "remote_asset"):
        if d.get(key):
            add("nineslice-local", "error",
                "%s %r declared; local means local"
                % (key, d.get(key)),
                "drop account, telemetry and remote assets",
                "local")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        compiled = _nineslice_compile_bundle(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("nineslice-invalid-input", "error", str(exc),
            "declare a bundle the compiler can hold", "ship")
        compiled = None
    if compiled is not None:
        facts = {"sizes": compiled["sizes"],
                 "corners_identical":
                     compiled["corners_identical"],
                 "centre_scale_max_x100":
                     compiled["centre_scale_max_x100"],
                 "compile_hash": compiled["compile_hash"],
                 "nineslice_ready": not any(
                     f["severity"] == "error"
                     for f in findings)}
        if d.get("compile_hash") is not None \
                and compiled["compile_hash"] \
                != d["compile_hash"]:
            add("nineslice-ship", "error",
                "compile hash does not recompute",
                "ship the recomputed compile", "ship")
            facts["nineslice_ready"] = False
        if complete:
            if rendered != compiled:
                add("nineslice-rendered-mismatch", "error",
                    "rendered nineslice compile differs "
                    "from nineslice_compile output",
                    "ship nineslice_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in NINESLICE_STATUSES:
        add("nineslice-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "ship")
    elif status == "failed":
        add("nineslice-output-failed", "error",
            "nineslice marked failed",
            "re-render the sheet; do not ship", "ship")
    return findings, complete, verified, facts


def _nineslice_evaluate(d):
    raw, complete, verified, facts = \
        _nineslice_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "nineslice-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without "
                            "a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "nineslice-accept-unknown-code",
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


def _nineslice_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("nineslice bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "stem", "sprite",
            "margins", "sizes", "bg", "constraints",
            "renderer", "nineslice_licence", "account",
            "telemetry", "api_key", "remote_asset",
            "measures", "outputs", "compile_hash")}
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def nineslice_gate_plan(d):
    """تخطّط بوابة nineslice: board/licence/title/
    stem/sprite/margins/sizes/bg/constraints/
    renderer/nineslice_licence + rendered/status/
    accepted. الجاهزية تحتاج صفر أخطاء واكتمالًا
    وتحققًا. (خطة المناطق هي nineslice_plan.)"""
    return _gate_plan("nineslice", _nineslice_normalise,
                      _nineslice_evaluate, d)


nineslice_check = _gate_check_fn(
    "nineslice", "a", _nineslice_evaluate,
    "nineslice_coverage", plan_name="nineslice_gate",
    doc="تتحقق من قاموس :func:`nineslice_gate_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


nineslice_report = _gate_report_fn(
    "nineslice", nineslice_check,
    doc="نتيجة البوابة + عدّات لكل كود.")


def nineslice_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة
    nineslice الخاصة (الكود ثم الشدة بين قوسين)."""
    result = nineslice_check(plan)
    lines = ["nineslice: %d error(s), %d warning(s), "
             "nineslice_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["nineslice_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"],
                                     f["severity"],
                                     f["message"]))
    return "\n".join(lines)


def nineslice_coverage():
    """ضمانات nineslice الإحدى عشرة، كلها مفروضة،
    مع تغطية خط صادقة: الوردة البيضاء تعيد
    الحساب بنفسها (الخطة تقسم المصدر والهدف تسع
    مناطق أربعة أركان وأربع حواف ومركزًا واحدًا
    تبلّط الصندوقين بالضبط، الأركان المصيّرة
    مطابقة بكسلًا لأركان المصدر عند كل حجم معلن
    مقاسة كتلة كتلة، الحواف تتمدد على محور واحد
    والمركز على المحورين بأقرب جار مقاسة ضد
    خريطة المصدر، التصيير بحجم المصدر يعيد
    الرمز بلا تغيير بكسلًا بكسل، هدف أصغر من
    الهوامش يسحق الأركان فيُرفض بخطأ أبدًا لا
    سحق صامت، مطابقة الأركان وتمدد الحواف
    والمركز والهوية ورفض السحق ومقاييس المركز
    مقاسة من التصييرات الحقيقية لا معلنة، الحدود
    المعلنة مقاسة والأحجام عند أرضيتها أو فوقها
    ومقياس المركز عند سقفه أو تحته، تصيير الحزمة
    نفسها مرتين يعطي ورقة ومواصفة مطابقة بايتًا،
    عقد MIT OR Apache-2.0 ولا كود ولا رسم مدمج
    أو منسوخ، التخطيط والتصيير والفحوص محليًا
    وبلا حساب ولا قياس ولا محرر مستضاف، الورقة
    والمواصفة تُشحنان حرفيًا مبصومتين والبصمات
    تعاد من البايتات الحقيقية)؛ محرر المضيف
    وعيناته ورسمه (دراسة AniCraft، MIT OR
    Apache-2.0 كما دوّنها القلم، عقد فقط) تبقى
    خارجًا."""
    return _gate_coverage(NINESLICE_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in NINESLICE_GUARANTEES])


def _handler(payload):
    """حكم film.nineslice على حزمة معلنة.

    بحمولة فيها title وsprite بلا rendered
    يُجمَّع العقد هنا أولًا (mode: "measure")؛
    بلا مخرج تُحكم الحزمة كما هي (mode:
    "declared")؛ حزمة داخل مفتاح bundle تُفك
    أولًا."""
    if not isinstance(payload, dict):
        raise ValueError("nineslice needs a dict payload")
    bundle = dict(payload.get("bundle") or payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("sprite") is None:
            raise ValueError(
                "nineslice needs rendered, or title+sprite")
        bundle["rendered"] = _nineslice_compile_bundle(bundle)
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = nineslice_report(nineslice_gate_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة تصيير تساعي الشرائح للرموز: الخطة تقسم المصدر والهدف تسع مناطق أربعة أركان وأربع حواف ومركزًا واحدًا تبلّط الصندوقين بالضبط، والأركان المصيّرة مطابقة بكسلًا لأركان المصدر عند كل حجم معلن مقاسة كتلة كتلة، والحواف تتمدد على محور واحد والمركز على المحورين بأقرب جار مقاسة ضد خريطة المصدر، والتصيير بحجم المصدر يعيد الرمز بلا تغيير بكسلًا بكسل، وهدف أصغر من الهوامش يسحق الأركان فيُرفض بخطأ أبدًا لا سحق صامت، ومطابقة الأركان وتمدد الحواف والمركز والهوية ورفض السحق ومقاييس المركز مقاسة من التصييرات الحقيقية لا معلنة، والحدود المعلنة مقاسة والأحجام عند أرضيتها أو فوقها ومقياس المركز عند سقفه أو تحته، وتصيير الحزمة نفسها مرتين يعطي ورقة ومواصفة مطابقة بايتًا، وعقد MIT OR Apache-2.0 ولا كود ولا رسم مدمج أو منسوخ، والتخطيط والتصيير والفحوص محليًا وبلا حساب ولا قياس عن بُعد ولا محرر مستضاف، والورقة والمواصفة تُشحنان حرفيًا مبصومتين والبصمات تعاد من البايتات الحقيقية وبيان وتصدير JSON وCSV قبل الشحن (nineslice nine slice symbol margins corners edges centre stretch crush panel render sheet)',
        'board{name}, licence, title, stem, sprite{w,h,fill,rects}, margins, sizes, bg, constraints, renderer, nineslice_licence, account, telemetry, api_key, remote_asset, measures, outputs, compile_hash, rendered? | title+sprite, accepted?'),
}


def nineslice_demo_bundle():
    # لوحة القلم الاصطناعية نفسها كبيانات إثبات:
    # رمز 90x60 خلفية كريمية وحدود 8 بكسلات
    # عنابية ومركز ذهبي، هوامش 12، وثلاثة أحجام
    # أركانها مطابقة (corners_identical=true).
    burgundy = [122, 31, 43, 255]
    bundle = {
        "board": {"name": "nineslice-panel-demo"},
        "licence": "contract-only",
        "title": "nineslice-panel-demo",
        "stem": "nineslice/panel",
        "sprite": {
            "w": 90, "h": 60,
            "fill": [245, 238, 220, 255],
            "rects": [
                {"x": 0, "y": 0, "w": 90, "h": 8,
                 "colour": burgundy},
                {"x": 0, "y": 52, "w": 90, "h": 8,
                 "colour": burgundy},
                {"x": 0, "y": 8, "w": 8, "h": 44,
                 "colour": burgundy},
                {"x": 82, "y": 8, "w": 8, "h": 44,
                 "colour": burgundy},
                {"x": 39, "y": 24, "w": 12, "h": 12,
                 "colour": [201, 162, 39, 255]}]},
        "margins": [12, 12, 12, 12],
        "sizes": [[90, 60], [220, 60], [220, 150]],
        "bg": [255, 255, 255, 255],
        "constraints": {"min_sizes": 3,
                        "max_centre_scale_x100": 400},
        "renderer": "nineslice-local",
        "nineslice_licence": {
            "code": "MIT OR Apache-2.0",
            "assets_bundled": False},
        "account": None, "telemetry": None,
        "api_key": None, "remote_asset": None}
    bundle["measures"] = nineslice_measure(bundle)
    bundle["outputs"] = nineslice_outputs(bundle)
    compiled = _nineslice_compile_bundle(bundle)
    bundle["compile_hash"] = compiled["compile_hash"]
    bundle["rendered"] = compiled
    return bundle
