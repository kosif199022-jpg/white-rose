"""
بوابة أصول 2.5D ككود على مسرح واحد مائل
(film.tiltstage).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``tiltstage`` في القلم الحي (blob fce1ee31،
sha256 e6ba0e81): أفكار سير عمل مدروسة 2026-12-12
من leduardo99/diorama (MIT كما دوّنها القلم، عقد
فقط؛ أصول لعبة 2.5D ككود: دعائم ومناظر وشخصيات
مجهّزة بمعدّات ومؤثرات وأيقونات عناصر وHUD تُرسم
في كاميرا وإضاءة مشتركتين واحدة، وتُصدَّر أوراق
سبرايت مع أطلس؛ وإعداد ملف مساحة يضبط حجم الخلية
مقابل الشخصية وارتفاع الجدار وهل تقف الجدران على
حدود الخلايا أم عبر مراكزها؛ وكل شيء حتمي، المصدر
نفسه البكسلات نفسها؛ وكل مجلد مهمة واحدة — src/
كود وsheets/ إعادة تصدير بسطر وassets/ مخرجات
وreview/ مسودة، والأخيران غير مُصدَّرين بالإصدار).
لا كود ولا نص ولا سمة ولا أصل منسوخ عدا بيانات
الإثبات الاصطناعية نفسها التي هي العقد. مصيّر
المضيف وعارضه يبقيان خارجًا: لا محرك يُشغَّل هنا.
البوابة تُسقط كل أصل فعلًا عبر الكاميرا المائلة
الواحدة، وتحزم كل إطار في أطلس الورقة وتقيس
تداخل المستطيلات وموضع المحور وموضع الجدار
وتباين السمة (أرضية الجودة) وحتمية إعادة التصيير
من بايتات حقيقية، وتصيّر ورقة السبرايت محليًا.
حقل رخصة الكود في حزمة القلم (``licence`` قاموس)
يُحمل هنا باسم ``stage_licence`` لأن ``licence``
في نمط الوردة هو عقد النقل نفسه؛ تصدير JSON
بصيغة حزمة القلم يعيد التسمية، ولا تتغير أي
بصمة إثبات.

الفرق عن القدرات القريبة (تحقّق من
capabilities.json: لا مكافئ مسجّل): ``film.layerrig``
تجهّز رسمة واحدة طبقات 2.5D؛ و``film.isostory``
قصة مخطط أيزومتري بإسقاط؛ و``film.flipbook``
و``film.cosprite`` و``film.sprite_manifest``
دفاتر وبيانات سبرايت؛ و``render.texture_atlas``
رصّ أطلس عام؛ و``film.stagegate``/``film.stagetime``
بوابات مسرح أخرى؛ tiltstage تحكم أصول 2.5D ككود
بكاميرا وإضاءة مشتركتين وملف مساحة يضبط الخلية
والجدار وحزم أطلس وتباين سمة وحتمية بكسلات
ومجلدات لكلٍّ مهمة واحدة.

- :func:`tiltstage_project` إسقاط أرضي إلى شاشة.
- :func:`tiltstage_atlas` حزم الإطارات وقياس التداخل.
- :func:`tiltstage_contrast` تباين ألوان الأصول.
- :func:`tiltstage_measure` قياسات المسرح المعادة.
- :func:`tiltstage_determinism` إعادة تصيير وبصمتان.
- :func:`tiltstage_compile` تجميع العقد وحكمه.
- :func:`tiltstage_png_bytes` ورقة السبرايت الحقيقية.
- :func:`tiltstage_outputs` المخرجات وبصماتها.
- :func:`tiltstage_manifest_text` بيان العقد.
- :func:`tiltstage_export_json_text` تصدير JSON.
- :func:`tiltstage_export_csv_text` تصدير CSV.
- :func:`tiltstage_demo_bundle` حزمة العرض الواقعية.
البوابة ``tiltstage_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, stem,
camera, profile, theme, sheet, assets, folders,
stage_licence, renderer, account, telemetry,
api_key, remote_asset, measures, outputs,
compile_hash, rendered, status, accepted} بتسع
ضمانات. الإعفاءات بكود دقيق + سبب. الفحص مربوط
بمصنع ``gate_check_fn`` المشترك، ومساعدا العدد
والبصمة مربوطان بالمشترك. تحذير واحد خاص
بالوردة: ميل كاميرا خارج 20..50 درجة (داخل حد
الخطأ 15..60) يجعل تقصير العمق متطرفًا فتحذّر
(القلم لا تحذير عنده؛ موثّق، ولا يغيّر حقائق
الإثبات الجيدة/السيئة).

حد صريح: مضيف leduardo99/diorama (MIT كما دوّنها
القلم، عقد فقط) ومصيّره وعارضه وسماته تبقى
خارجًا؛ البوابة تحسب وتصيّر وتحكم هنا محليًا
فقط، ولا يُدّعى أن المضيف شُغّل.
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

CAPABILITY = "film.tiltstage"

TILTSTAGE_GUARANTEES = (
    ("camera", "one shared tilted camera and light: an asset "
     "declaring its own camera or light blocks"),
    ("profile", "space profile really sizes the stage: cell px, "
     "character/wall heights in cells, walls on borders or "
     "through centres — every wall obeys the profile"),
    ("atlas", "every frame packs into the sheet; atlas rects "
     "are measured for overlap and sheet bounds, pivots sit "
     "inside their frame"),
    ("deterministic", "same source, same pixels: the sheet is "
     "rendered twice and the byte hashes must match"),
    ("quality", "the look is the project's own theme, but the "
     "engine keeps a quality floor: theme colours must clear "
     "a measured contrast against the sheet background"),
    ("folders", "every folder one job: src/ and sheets/ are "
     "versioned, assets/ and review/ are not; sheets list "
     "exactly the exported assets"),
    ("licence", "contract MIT; no code, theme or asset bundled "
     "or copied"),
    ("local", "projection, packing and sheet render run "
     "locally; no account, telemetry or hosted renderer"),
    ("ship", "compile shipped verbatim and hashed"))
TILTSTAGE_STATUSES = ("completed", "failed")
TILTSTAGE_LOCAL = ("local", "mock", "living-pen",
                   "tiltstage-local", "browser-local")
TILTSTAGE_KINDS = ("prop", "scenery", "character", "gear",
                   "effect", "icon", "hud")
TILTSTAGE_WALLS = ("border", "centre")
TILTSTAGE_MIN_CONTRAST = 0.18

_tiltstage_num = _gate_num_finite_named
_tiltstage_hash = _gate_hash


def _assets(bundle):
    assets = bundle.get("assets") or []
    if not assets:
        raise ValueError("no assets on the stage")
    seen = set()
    for asset in assets:
        name = asset.get("name")
        if not name or name in seen:
            raise ValueError("asset name %r missing or "
                             "duplicated" % name)
        seen.add(name)
        if asset.get("kind") not in TILTSTAGE_KINDS:
            raise ValueError("%s kind %r; one of %r"
                             % (name, asset.get("kind"),
                                TILTSTAGE_KINDS))
        if int(asset.get("frames") or 0) < 1:
            raise ValueError("%s has no frames" % name)
    return assets


def tiltstage_project(bundle, asset):
    """أرضي (x, y, z) بالخلايا إلى بكسل شاشة،
    كاميرا واحدة: العمق يُقصَّر بجيب تمام الميل
    والارتفاع يرفع نقطة الشاشة."""
    cam = bundle.get("camera") or {}
    prof = bundle.get("profile") or {}
    cell = float(prof.get("cell_px") or 0)
    tilt = math.radians(float(cam.get("tilt_deg") or 0))
    x = float(asset.get("x") or 0)
    y = float(asset.get("y") or 0)
    z = float(asset.get("z") or 0)
    return [round(x * cell, 4),
            round((y * math.cos(tilt) - z) * cell, 4)]


def tiltstage_atlas(bundle):
    """حزم كل إطار بترتيب الصفوف؛ قياس التداخل
    وحدود الورقة من المستطيلات نفسها."""
    sheet = bundle.get("sheet") or {}
    fw = int(sheet.get("frame_w") or 0)
    fh = int(sheet.get("frame_h") or 0)
    cols = int(sheet.get("cols") or 0)
    if fw < 8 or fh < 8 or cols < 1:
        raise ValueError("sheet frame %dx%d cols %d"
                         % (fw, fh, cols))
    rects, i = [], 0
    for asset in _assets(bundle):
        for frame in range(int(asset["frames"])):
            rects.append({"asset": asset["name"],
                          "frame": frame,
                          "x": (i % cols) * fw,
                          "y": (i // cols) * fh,
                          "w": fw, "h": fh})
            i += 1
    rows = (len(rects) + cols - 1) // cols
    overlaps = 0
    for p in range(len(rects)):
        for q in range(p + 1, len(rects)):
            r, s = rects[p], rects[q]
            if (r["x"] < s["x"] + s["w"]
                    and s["x"] < r["x"] + r["w"]
                    and r["y"] < s["y"] + s["h"]
                    and s["y"] < r["y"] + r["h"]):
                overlaps += 1
    return {"rects": rects, "rows": rows,
            "sheet_w": cols * fw, "sheet_h": rows * fh,
            "overlaps": overlaps}


def _luminance(rgb):
    r, g, b = [float(c) / 255.0 for c in rgb]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def tiltstage_contrast(bundle):
    """تباين كل أصل ضد خلفية الورقة، بالاسم."""
    theme = bundle.get("theme") or {}
    bg = theme.get("background") or [0, 0, 0]
    out = {}
    for asset in _assets(bundle):
        colour = asset.get("colour") or theme.get("ink")
        if colour:
            out[asset["name"]] = round(
                abs(_luminance(colour) - _luminance(bg)), 4)
    return out


def tiltstage_measure(bundle):
    """قياسات المسرح المعادة من الأصول والأطلس
    والتباين، لا من الإعلان."""
    assets = _assets(bundle)
    atlas = tiltstage_atlas(bundle)
    prof = bundle.get("profile") or {}
    contrasts = list(tiltstage_contrast(bundle).values())
    walls = [a for a in assets if a.get("wall")]
    return {
        "assets": len(assets),
        "frames": len(atlas["rects"]),
        "kinds": len({a["kind"] for a in assets}),
        "sheet_w": atlas["sheet_w"],
        "sheet_h": atlas["sheet_h"],
        "overlaps": atlas["overlaps"],
        "walls": len(walls),
        "min_contrast": round(min(contrasts), 4)
        if contrasts else 0.0,
        "cell_px": prof.get("cell_px")}


def tiltstage_png_bytes(bundle):
    """ورقة السبرايت الحقيقية: كل إطار مرسوم في
    مستطيله عند محوره، بقفزة إطار حتمية."""
    from PIL import Image, ImageDraw
    atlas = tiltstage_atlas(bundle)
    theme = bundle.get("theme") or {}
    bg = tuple(theme.get("background") or (240, 232, 216))
    img = Image.new("RGB", (atlas["sheet_w"],
                            atlas["sheet_h"]), bg)
    draw = ImageDraw.Draw(img)
    by_name = {a["name"]: a for a in _assets(bundle)}
    for rect in atlas["rects"]:
        asset = by_name[rect["asset"]]
        colour = tuple(asset.get("colour")
                       or theme.get("ink") or (90, 60, 130))
        px, py = (asset.get("pivot") or [0.5, 0.9])
        cx = rect["x"] + px * rect["w"]
        base = rect["y"] + py * rect["h"]
        bob = (rect["frame"] % 4) * 2
        w = max(6, int(rect["w"]
                       * float(asset.get("w") or 0.5)))
        h = max(8, int(rect["h"]
                       * float(asset.get("h") or 0.6)))
        draw.ellipse([cx - w / 2, base - h - bob,
                      cx + w / 2, base - bob],
                     fill=colour, outline=(40, 32, 24))
        draw.line([rect["x"], base,
                   rect["x"] + rect["w"], base],
                  fill=(150, 130, 100))
        draw.text((rect["x"] + 3, rect["y"] + 2),
                  "%s%d" % (rect["asset"][:4],
                            rect["frame"]),
                  fill=(60, 45, 35))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def tiltstage_determinism(bundle):
    """تصيير الورقة مرتين من نسختين وبصمتا
    البايتات؛ المصدر نفسه البكسلات نفسها."""
    import copy
    first = tiltstage_png_bytes(bundle)
    second = tiltstage_png_bytes(copy.deepcopy(bundle))
    return {"first_hash": _tiltstage_hash(first.hex()),
            "second_hash": _tiltstage_hash(second.hex()),
            "identical": first == second}


def tiltstage_outputs(bundle):
    """ورقة + أطلس CSV، بصمات معادة من البايتات
    والنص الحقيقيين."""
    stem = bundle.get("stem") or "project"
    sheet = tiltstage_png_bytes(bundle)
    return {
        "sheet": {"file": stem + "_sheet.png",
                  "hash": _tiltstage_hash(sheet.hex())},
        "atlas": {"file": stem + "_atlas.csv",
                  "hash": _tiltstage_hash(
                      tiltstage_export_csv_text(bundle))}}


def tiltstage_compile(title, bundle):
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    m = tiltstage_measure(bundle)
    body = {"title": title, "assets": m["assets"],
            "frames": m["frames"], "kinds": m["kinds"],
            "sheet": [m["sheet_w"], m["sheet_h"]],
            "overlaps": m["overlaps"],
            "outputs": {k: v["file"] for k, v in
                        tiltstage_outputs(bundle).items()}}
    body["compile_hash"] = _tiltstage_hash(body)
    return body


def _tiltstage_compile_bundle(b):
    return tiltstage_compile(b.get("title"), b)


def tiltstage_manifest_text(bundle):
    compiled = _tiltstage_compile_bundle(bundle)
    outputs = tiltstage_outputs(bundle)
    lines = ["tiltstage %s" % compiled["title"],
             "assets %d frames %d kinds %d sheet %dx%d "
             "overlaps %d"
             % (compiled["assets"], compiled["frames"],
                compiled["kinds"], compiled["sheet"][0],
                compiled["sheet"][1], compiled["overlaps"])]
    for kind in ("sheet", "atlas"):
        lines.append("%s %s %s" % (kind,
                                   outputs[kind]["file"],
                                   outputs[kind]["hash"]))
    lines.append("compile %s" % compiled["compile_hash"])
    return "\n".join(lines) + "\n"


def tiltstage_export_json_text(bundle):
    return json.dumps(bundle, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def tiltstage_export_csv_text(bundle):
    atlas = tiltstage_atlas(bundle)
    by_name = {a["name"]: a for a in _assets(bundle)}
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["asset", "kind", "frame", "x", "y",
                     "w", "h", "pivot_x", "pivot_y",
                     "screen_x", "screen_y"])
    for rect in atlas["rects"]:
        asset = by_name[rect["asset"]]
        sx, sy = tiltstage_project(bundle, asset)
        px, py = asset.get("pivot") or [0.5, 0.9]
        writer.writerow([rect["asset"], asset["kind"],
                         rect["frame"], rect["x"],
                         rect["y"], rect["w"], rect["h"],
                         px, py, sx, sy])
    return buf.getvalue()


def _tiltstage_raw_findings(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("tiltstage-invalid-input", "error",
            "tiltstage bundle must be a dict",
            "declare a tiltstage bundle", "local")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("tiltstage-board-undeclared", "error",
            "tiltstage name not declared",
            "declare board {name}", "local")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("tiltstage-licence", "error",
            "licence %r is not contract-only "
            "(leduardo99/diorama, MIT as Pen documented "
            "2026-12-12; 2.5D assets as code on one "
            "tilted stage; house pattern contract-only, "
            "host renderer/viewer/theme outside, no code "
            "or text copied)" % (d.get("licence"),),
            "declare contract-only; no code copied",
            "licence")
    try:
        m = tiltstage_measure(d)
        assets = _assets(d)
        atlas = tiltstage_atlas(d)
    except (ValueError, TypeError, IndexError,
            KeyError) as exc:
        add("tiltstage-atlas", "error",
            "stage does not pack: %s" % exc,
            "declare assets the atlas can pack", "atlas")
        return findings, isinstance(d.get("rendered"), dict), \
            False, {}
    declared = d.get("measures") or {}
    for key in ("assets", "frames", "kinds", "sheet_w",
                "sheet_h", "overlaps", "walls",
                "min_contrast"):
        if declared.get(key) != m[key]:
            add("tiltstage-atlas", "error",
                "measures declare %s=%r, stage measures %r"
                % (key, declared.get(key), m[key]),
                "ship the recomputed measures", "atlas")
    missing_kinds = [k for k in TILTSTAGE_KINDS
                     if k not in {a["kind"] for a in assets}]
    if missing_kinds:
        add("tiltstage-atlas", "error",
            "stage misses kinds %s; props, scenery, "
            "character, gear, effect, icon and hud share "
            "the stage" % ", ".join(missing_kinds),
            "declare every asset kind", "atlas")
    cam = d.get("camera") or {}
    try:
        tilt = _tiltstage_num(cam.get("tilt_deg"), "tilt_deg")
    except ValueError as exc:
        add("tiltstage-camera", "error", str(exc),
            "declare a finite tilt", "camera")
        tilt = 0.0
    if not 15 <= tilt <= 60:
        add("tiltstage-camera", "error",
            "tilt %r; a tilted top-down stage sits "
            "15..60 degrees" % cam.get("tilt_deg"),
            "tilt the shared camera 15..60 degrees",
            "camera")
    elif not 20 <= tilt <= 50:
        add("tiltstage-extreme-tilt", "warning",
            "tilt %s is near the stage limit; depth "
            "foreshortening is extreme" % (tilt,),
            "keep the tilt within 20..50 degrees or "
            "accept the extreme stage", "camera")
    for key in ("light_azimuth", "light_elevation"):
        if cam.get(key) is None:
            add("tiltstage-camera", "error",
                "shared %s undeclared" % key,
                "declare one shared light", "camera")
    for asset in assets:
        for key in ("camera", "light", "tilt_deg"):
            if asset.get(key) is not None:
                add("tiltstage-camera", "error",
                    "%s declares its own %s; one shared "
                    "camera and light for the stage"
                    % (asset["name"], key),
                    "share the stage camera and light",
                    "camera")
        pivot = asset.get("pivot") or [None, None]
        try:
            px, py = pivot
            inside = 0 <= px <= 1 and 0 <= py <= 1
        except (TypeError, ValueError):
            inside = False
        if not inside:
            add("tiltstage-atlas", "error",
                "%s pivot %r outside its frame"
                % (asset["name"], asset.get("pivot")),
                "keep pivots inside their frame", "atlas")
    if m["overlaps"]:
        add("tiltstage-atlas", "error",
            "%d atlas rects overlap; frames would bleed "
            "into each other" % m["overlaps"],
            "pack frames without overlap", "atlas")
    for rect in atlas["rects"]:
        if rect["x"] + rect["w"] > atlas["sheet_w"] \
                or rect["y"] + rect["h"] > atlas["sheet_h"]:
            add("tiltstage-atlas", "error",
                "%s frame %d leaves the sheet"
                % (rect["asset"], rect["frame"]),
                "keep every frame inside the sheet",
                "atlas")
    prof = d.get("profile") or {}
    if prof.get("wall_placement") not in TILTSTAGE_WALLS:
        add("tiltstage-profile", "error",
            "wall_placement %r; one of %r"
            % (prof.get("wall_placement"), TILTSTAGE_WALLS),
            "place walls on borders or through centres",
            "profile")
    for key in ("cell_px", "char_h_cells", "wall_h_cells"):
        try:
            value = _tiltstage_num(prof.get(key), key)
        except ValueError as exc:
            add("tiltstage-profile", "error", str(exc),
                "size the stage in the profile", "profile")
            continue
        if not value > 0:
            add("tiltstage-profile", "error",
                "profile %s %r; the preset must size "
                "the stage" % (key, prof.get(key)),
                "size the stage in the profile", "profile")
    for asset in assets:
        if asset.get("wall") and asset["wall"] != prof.get(
                "wall_placement"):
            add("tiltstage-profile", "error",
                "wall %s stands %s, profile says %s"
                % (asset["name"], asset["wall"],
                   prof.get("wall_placement")),
                "stand every wall as the profile says",
                "profile")
        if asset["kind"] == "character" and abs(
                float(asset.get("h_cells") or 0)
                - float(prof.get("char_h_cells") or 0)) > 0.01:
            add("tiltstage-profile", "error",
                "character %s is %r cells tall, profile "
                "character is %r"
                % (asset["name"], asset.get("h_cells"),
                   prof.get("char_h_cells")),
                "size characters by the profile", "profile")
    if m["min_contrast"] < TILTSTAGE_MIN_CONTRAST:
        add("tiltstage-quality", "error",
            "theme contrast %.3f below the %.2f quality "
            "floor; assets vanish into the sheet"
            % (m["min_contrast"], TILTSTAGE_MIN_CONTRAST),
            "clear the measured contrast floor", "quality")
    folders = d.get("folders") or {}
    for name, versioned in (("src", True), ("sheets", True),
                            ("assets", False),
                            ("review", False)):
        got = (folders.get(name) or {}).get("versioned")
        if got is not versioned:
            add("tiltstage-folders", "error",
                "%s/ versioned=%r; output and scratch stay "
                "unversioned, code and sheet listings are "
                "versioned" % (name, got),
                "give every folder one job", "folders")
    listed = (folders.get("sheets") or {}).get("exports")
    if listed != [a["name"] for a in assets]:
        add("tiltstage-folders", "error",
            "sheets/ exports %r, stage exports %r"
            % (listed, [a["name"] for a in assets]),
            "list exactly the exported assets", "folders")
    try:
        det = tiltstage_determinism(d)
        if not det["identical"]:
            add("tiltstage-deterministic", "error",
                "re-render differs; same source must give "
                "same pixels",
                "make the sheet render deterministic",
                "deterministic")
    except (ValueError, TypeError, IndexError,
            KeyError) as exc:
        add("tiltstage-deterministic", "error",
            "sheet does not re-render: %s" % exc,
            "render the sheet locally", "deterministic")
    stage_licence = d.get("stage_licence") or {}
    if stage_licence.get("code") != "MIT":
        add("tiltstage-licence", "error",
            "stage licence %r; contract is MIT"
            % (stage_licence,),
            "declare the MIT contract", "licence")
    if stage_licence.get("assets_bundled"):
        add("tiltstage-licence", "error",
            "code/theme assets bundled; the gate carries "
            "the contract, not the drawing",
            "bundle no code, theme or asset", "licence")
    try:
        outputs = tiltstage_outputs(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("tiltstage-invalid-input", "error", str(exc),
            "declare a bundle outputs can hold", "ship")
        outputs = {}
    declared_out = d.get("outputs") or {}
    for kind in ("sheet", "atlas"):
        got = declared_out.get(kind) or {}
        want = outputs.get(kind) or {}
        if got.get("file") != want.get("file"):
            add("tiltstage-ship", "error",
                "%s output %r, gate writes %r"
                % (kind, got.get("file"), want.get("file")),
                "write sheet + atlas", "ship")
        elif got.get("hash") != want.get("hash"):
            add("tiltstage-ship", "error",
                "%s hash does not recompute from the "
                "real bytes" % kind,
                "ship the recomputed output hashes", "ship")
    if d.get("renderer") not in TILTSTAGE_LOCAL:
        add("tiltstage-local", "error",
            "renderer %r is not local" % d.get("renderer"),
            "render locally", "local")
    for key in ("account", "telemetry", "api_key",
                "remote_asset"):
        if d.get(key):
            add("tiltstage-local", "error",
                "%s %r declared; local means local"
                % (key, d.get(key)),
                "drop account, telemetry and remote assets",
                "local")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        compiled = _tiltstage_compile_bundle(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("tiltstage-invalid-input", "error", str(exc),
            "declare a bundle the compiler can hold", "ship")
        compiled = None
    if compiled is not None:
        facts = {"assets": compiled["assets"],
                 "frames": compiled["frames"],
                 "kinds": compiled["kinds"],
                 "overlaps": compiled["overlaps"],
                 "compile_hash": compiled["compile_hash"],
                 "tiltstage_ready": not any(
                     f["severity"] == "error"
                     for f in findings)}
        if d.get("compile_hash") is not None \
                and compiled["compile_hash"] \
                != d["compile_hash"]:
            add("tiltstage-ship", "error",
                "compile hash does not recompute",
                "ship the recomputed compile", "ship")
            facts["tiltstage_ready"] = False
        if complete:
            if rendered != compiled:
                add("tiltstage-rendered-mismatch", "error",
                    "rendered tiltstage compile differs "
                    "from tiltstage_compile output",
                    "ship tiltstage_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in TILTSTAGE_STATUSES:
        add("tiltstage-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "ship")
    elif status == "failed":
        add("tiltstage-output-failed", "error",
            "tiltstage marked failed",
            "recompile the stage; do not ship", "ship")
    return findings, complete, verified, facts


def _tiltstage_evaluate(d):
    raw, complete, verified, facts = \
        _tiltstage_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "tiltstage-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without "
                            "a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "tiltstage-accept-unknown-code",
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


def _tiltstage_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("tiltstage bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "stem", "camera",
            "profile", "theme", "sheet", "assets",
            "folders", "stage_licence", "renderer",
            "account", "telemetry", "api_key",
            "remote_asset", "measures", "outputs",
            "compile_hash")}
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def tiltstage_plan(d):
    """تخطّط بوابة tiltstage: board/licence/title/
    stem/camera/profile/theme/sheet/assets/folders/
    stage_licence/renderer + rendered/status/accepted.
    الجاهزية تحتاج صفر أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("tiltstage", _tiltstage_normalise,
                      _tiltstage_evaluate, d)


tiltstage_check = _gate_check_fn(
    "tiltstage", "a", _tiltstage_evaluate,
    "tiltstage_coverage",
    doc="تتحقق من قاموس :func:`tiltstage_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


tiltstage_report = _gate_report_fn(
    "tiltstage", tiltstage_check,
    doc="نتيجة البوابة + عدّات لكل كود.")


def tiltstage_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة
    tiltstage الخاصة (الكود ثم الشدة بين قوسين)."""
    result = tiltstage_check(plan)
    lines = ["tiltstage: %d error(s), %d warning(s), "
             "tiltstage_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["tiltstage_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"],
                                     f["severity"],
                                     f["message"]))
    return "\n".join(lines)


def tiltstage_coverage():
    """ضمانات tiltstage التسع، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تعيد الحساب
    بنفسها (كاميرا وإضاءة مائلتان مشتركتان وأصل
    يعلن كاميرته أو إضاءته يحظر، ملف مساحة يضبط
    المسرح فعلًا بكسل الخلية وارتفاعي الشخصية
    والجدار بالخلايا والجدران على الحدود أو عبر
    المراكز وكل جدار يطيع الملف، كل إطار يحزم في
    الورقة ومستطيلات الأطلس تقاس للتداخل وحدود
    الورقة والمحاور داخل إطاراتها، المصدر نفسه
    البكسلات نفسها والورقة تصيّر مرتين وبصمتا
    البايتات تتطابقان، المظهر سمة المشروع لكن
    المحرك يبقي أرضية جودة وألوان السمة تجتاز
    تباينًا مقاسًا ضد خلفية الورقة، كل مجلد مهمة
    واحدة وsrc وsheets مُصدَّران بالإصدار وassets
    وreview لا وsheets تسرد الأصول المصدرة بالضبط،
    عقد MIT ولا كود ولا سمة ولا أصل مدمج أو
    منسوخ، إسقاط وحزم وتصيير ورقة محليًا وبلا
    حساب ولا قياس ولا مصيّر مستضاف)؛ مصيّر المضيف
    وعارضه وسماته (leduardo99/diorama، MIT كما
    دوّنها القلم، عقد فقط) تبقى خارجًا."""
    return _gate_coverage(TILTSTAGE_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in TILTSTAGE_GUARANTEES])


def _handler(payload):
    """حكم film.tiltstage على حزمة معلنة.

    بحمولة فيها title وassets بلا rendered يُجمَّع
    العقد هنا أولًا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")؛ حزمة
    داخل مفتاح bundle تُفك أولًا."""
    if not isinstance(payload, dict):
        raise ValueError("tiltstage needs a dict payload")
    bundle = dict(payload.get("bundle") or payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("assets") is None:
            raise ValueError(
                "tiltstage needs rendered, or title+assets")
        bundle["rendered"] = _tiltstage_compile_bundle(bundle)
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = tiltstage_report(tiltstage_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة أصول 2.5D ككود على مسرح واحد مائل: كاميرا وإضاءة مائلتان مشتركتان وأصل يعلن كاميرته أو إضاءته يحظر، وملف مساحة يضبط المسرح فعلًا بكسل الخلية وارتفاعي الشخصية والجدار بالخلايا والجدران على حدود الخلايا أو عبر مراكزها وكل جدار يطيع الملف، وكل إطار يحزم في ورقة السبرايت ومستطيلات الأطلس تقاس للتداخل وحدود الورقة والمحاور تجلس داخل إطاراتها، والمصدر نفسه البكسلات نفسها والورقة تصيّر مرتين وبصمتا البايتات يجب أن تتطابقا، والمظهر سمة المشروع نفسه لكن المحرك يبقي أرضية جودة وألوان السمة تجتاز تباينًا مقاسًا ضد خلفية الورقة، وكل مجلد مهمة واحدة وsrc وsheets مُصدَّران بالإصدار وassets وreview غير مُصدَّرين وsheets تسرد الأصول المصدرة بالضبط، وعقد MIT ولا كود ولا سمة ولا أصل مدمج أو منسوخ، وإسقاط وحزم وتصيير ورقة محليًا وبلا حساب ولا قياس عن بُعد ولا مصيّر مستضاف، والتجميع يُشحن حرفيًا مبصومًا وورقة سبرايت PNG وبيان وتصدير JSON وCSV قبل الشحن (tiltstage camera profile atlas deterministic quality folders licence local ship diorama sprite sheet pivot wall contrast)',
        'board{name}, licence, title, stem, camera, profile, theme, sheet, assets, folders, stage_licence, renderer, account, telemetry, api_key, remote_asset, measures, outputs, compile_hash, rendered? | title+assets, accepted?'),
}


def tiltstage_demo_bundle():
    assets = [
        {"name": "hero", "kind": "character", "x": 2, "y": 3,
         "z": 0, "w": 0.5, "h": 0.75, "h_cells": 1.6,
         "frames": 4, "pivot": [0.5, 0.92],
         "colour": [150, 40, 60]},
        {"name": "scarf", "kind": "gear", "x": 2, "y": 3,
         "z": 1.2, "w": 0.4, "h": 0.25, "frames": 4,
         "pivot": [0.5, 0.5], "colour": [110, 30, 45]},
        {"name": "wall-n", "kind": "scenery", "x": 0, "y": 0,
         "z": 0, "w": 0.95, "h": 0.7, "frames": 1,
         "wall": "border", "pivot": [0.5, 0.95],
         "colour": [90, 100, 120]},
        {"name": "wall-w", "kind": "scenery", "x": 0, "y": 2,
         "z": 0, "w": 0.6, "h": 0.7, "frames": 1,
         "wall": "border", "pivot": [0.5, 0.95],
         "colour": [80, 95, 115]},
        {"name": "crate", "kind": "prop", "x": 4, "y": 2,
         "z": 0, "w": 0.55, "h": 0.45, "frames": 1,
         "pivot": [0.5, 0.95], "colour": [150, 105, 55]},
        {"name": "lamp", "kind": "prop", "x": 5, "y": 4,
         "z": 0, "w": 0.3, "h": 0.8, "frames": 2,
         "pivot": [0.5, 0.95], "colour": [200, 160, 40]},
        {"name": "splash", "kind": "effect", "x": 3, "y": 5,
         "z": 0, "w": 0.7, "h": 0.35, "frames": 3,
         "pivot": [0.5, 0.9], "colour": [40, 110, 170]},
        {"name": "key-icon", "kind": "icon", "x": 0, "y": 0,
         "z": 0, "w": 0.45, "h": 0.45, "frames": 1,
         "pivot": [0.5, 0.5], "colour": [180, 140, 30]},
        {"name": "hearts", "kind": "hud", "x": 0, "y": 0,
         "z": 0, "w": 0.8, "h": 0.3, "frames": 2,
         "pivot": [0.5, 0.5], "colour": [190, 45, 70]}]
    bundle = {
        "board": {"name": "tiltstage-harbour-demo"},
        "licence": "contract-only",
        "title": "tiltstage-harbour-demo",
        "stem": "tiltstage/harbour",
        "camera": {"tilt_deg": 35, "light_azimuth": 225,
                   "light_elevation": 50},
        "profile": {"genre": "jrpg", "cell_px": 48,
                    "char_h_cells": 1.6, "wall_h_cells": 2.2,
                    "wall_placement": "border"},
        "theme": {"background": [240, 232, 216],
                  "ink": [60, 45, 35]},
        "sheet": {"frame_w": 96, "frame_h": 128, "cols": 5},
        "assets": assets,
        "folders": {
            "src": {"versioned": True},
            "sheets": {"versioned": True,
                       "exports": [a["name"]
                                   for a in assets]},
            "assets": {"versioned": False},
            "review": {"versioned": False}},
        "renderer": "tiltstage-local",
        "stage_licence": {"code": "MIT",
                          "assets_bundled": False},
        "account": None, "telemetry": None,
        "api_key": None, "remote_asset": None}
    m = tiltstage_measure(bundle)
    bundle["measures"] = {k: m[k] for k in (
        "assets", "frames", "kinds", "sheet_w", "sheet_h",
        "overlaps", "walls", "min_contrast")}
    bundle["outputs"] = tiltstage_outputs(bundle)
    compiled = _tiltstage_compile_bundle(bundle)
    bundle["compile_hash"] = compiled["compile_hash"]
    bundle["rendered"] = compiled
    return bundle
