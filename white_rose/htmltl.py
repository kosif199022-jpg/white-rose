"""بوابة عقد الخط الزمني HTML (film.htmltl).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``htmltl`` في القلم الحي: صفحة HTML محلية
بملف وبصمة وعرض وارتفاع وحتمية معلنة (لا عشوائية
ولا ساعة حائط ولا مصدر بعيد)، ومشاهد تبلط القطعة
بنص لكل مشهد، وعناصر موقّتة مرتبطة بمشاهد معروفة
بنوع وحركة وتخفيف وعمق z وتبقى داخل مشهدها بلا
تصادم z بين المتداخلة، وأصول محلية مبصومة وخط
مطلوب عند وجود عنصر نصي، وتعليقات تغطي القطعة
بقطع محدودة الكلمات، وتصدير mp4 مطلوب بمعدل
القطعة ومقاس الصفحة، ومجسّات {t_s, expect_scene,
expect_element} تُتحقق ضد الخط، وحالة أي زمن
حتمية ومُجزّأة. نموذج clawnify/OpenMotion مدروس
منها (MIT، 5 نجوم كما دوّن القلم، مبني على
HyperFrames Apache-2.0؛ عقد فقط، المضيف خارجًا)
— لا مضيف ولا كود ولا نص مضمّن، ولا يُدّعى أن
تطبيق المضيف أو متصفحه أو مصيّره شُغّلت.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل؛
بحث htmltl وOpenMotion وclawnify في white_rose
لم يجد شيئًا): ``film.stagetime`` رسوم مسرح،
و``film.beatgrid`` ريل إيقاع، و``film.frameeval``
مفاتيح طبقات؛ لا شيء قبلها جمّع عقد صفحة HTML
والمشاهد والعناصر الموقّتة والأصول المحلية
والتصيير الحتمي في بوابة واحدة.

- :func:`htmltl_compile` تجميع العقد.
- :func:`htmltl_at` حالة القطعة عند زمن.
- :func:`htmltl_export_json_text` تصدير JSON.
- :func:`htmltl_export_csv_text` تصدير CSV.
- :func:`htmltl_png_bytes` ورقة خط زمني PNG.
- :func:`htmltl_svg_text` أشرطة مشاهد SVG.
- :func:`htmltl_chapters_text` فصول المشاهد.
- :func:`htmltl_manifest_text` بيان الصفحة.
- البوابة ``htmltl_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, page, scenes, duration_s, fps, elements,
  assets, captions, exports, probes, rendered,
  status, accepted} بسبع ضمانات.
  الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف clawnify/OpenMotion (MIT، عقد
فقط) وتطبيقه ومتصفحه ومصيّره يبقون خارجًا؛
البوابة تجمّع وتقيّم وتحكم هنا محليًا.
"""

import hashlib
import json

from .gate_report import gate_plan as _gate_plan
from .gate_report import gate_check as _gate_check
from .gate_report import gate_report as _gate_report
from .gate_report import gate_text as _gate_text
from .gate_report import \
    gate_apply_accepted as _gate_apply_accepted
from .gate_report import \
    gate_evaluate as _gate_evaluate
from .gate_report import \
    gate_coverage as _gate_coverage
from .gate_report import \
    gate_finding_adder_declared as \
    _gate_finding_adder_declared
from .gate_report import \
    gate_normalise as _gate_normalise

CAPABILITY = "film.htmltl"

HTMLTL_GUARANTEES = (
    ("declared", "page named and licence "
     "contract-only (clawnify/OpenMotion, MIT; "
     "HTML timeline contract -- house pattern "
     "contract-only, host outside, no code or "
     "text copied, and a claimed non-contract "
     "licence blocks)"),
    ("page", "the HTML page declares file, hash, "
     "width and height and is deterministic: a "
     "missing hash, a non-positive size, random "
     "or wall-clock behaviour, or a remote "
     "http(s) source blocks"),
    ("scenes", "scenes tile the piece with copy "
     "each; an overlap, gap, missing copy or "
     "duplicate scene blocks and a scene under "
     "one second warns"),
    ("elements", "timed elements bind known "
     "scenes, declare kind, animation and easing "
     "and stay inside their scene; an unknown "
     "scene, bad kind/animation/easing, an "
     "element outside its scene or a z clash "
     "between overlapping elements blocks"),
    ("assets", "assets are local and hashed: a "
     "remote URL, a missing hash or a duplicate "
     "asset blocks; a font asset is required "
     "when any text element is declared"),
    ("captions", "captions cover the piece with "
     "bounded words per chunk; coverage under "
     "half blocks and over 4 words/s warns"),
    ("totals", "totals are measured: scenes, "
     "elements, assets, caption coverage; "
     "exports declare a required mp4 at the "
     "piece fps and page size, probes {t_s, "
     "expect_scene, expect_element} verify the "
     "timeline, htmltl_at is deterministic and "
     "hashed, out-of-range refused, and report, "
     "sheet, SVG, manifest and export JSON/CSV "
     "are compiled deterministically and hashed"),
)
HTMLTL_STATUSES = ("completed", "failed")
HTMLTL_MAX_ITEMS = 65536
HTMLTL_ELEMENT_KINDS = ("text", "image", "shape",
                        "video", "audio", "other")
HTMLTL_ANIMATIONS = ("none", "fade", "slide",
                     "scale", "wipe", "other")
HTMLTL_EASINGS = ("linear", "ease_in", "ease_out",
                  "ease_in_out", "step", "other")
HTMLTL_ASSET_KINDS = ("image", "font", "audio",
                      "video", "css", "js", "other")
HTMLTL_EXPORT_KINDS = ("mp4", "mov", "srt", "vtt",
                       "wav", "other")


def _htmltl_num(value, what):
    what = "htmltl " + what
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)):
        raise ValueError("%s must be a number" % what)
    out = float(value)
    if out != out or out in (float("inf"),
                             float("-inf")):
        raise ValueError("%s must be finite" % what)
    return out


def _htmltl_state(req, t_s):
    """حالة محسوبة عند ``t_s``: إطار ومشهد وعناصر
    نشطة مرتبة بـz مع تقدّم كل عنصر وتعليق؛
    مُجزّأة وحتمية."""
    scene = None
    for row in req["scenes"]:
        if row["start_s"] <= t_s < row["end_s"]:
            scene = row["id"]
            break
    active = []
    for row in req["elements"]:
        if row["start_s"] <= t_s < row["end_s"]:
            span = row["end_s"] - row["start_s"]
            active.append({
                "id": row["id"], "kind": row["kind"],
                "z": row["z"],
                "progress": round(
                    (t_s - row["start_s"]) / span, 6)
                if span > 0 else 0.0})
    active.sort(key=lambda r: (r["z"], r["id"]))
    caption = None
    for row in req["captions"]:
        if row["start_s"] <= t_s < row["end_s"]:
            caption = row["text"]
            break
    state = {"t_s": round(t_s, 6),
             "frame": int(t_s * req["fps"]),
             "scene": scene, "elements": active,
             "caption": caption}
    state["sha256"] = hashlib.sha256(json.dumps(
        state, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return state


def htmltl_compile(title, page, scenes,
                   duration_s=None, fps=30,
                   elements=None, assets=None,
                   captions=None, exports=None,
                   probes=None):
    """تجمّع عقد خط زمني HTML: صفحة ومشاهد مبلطة
    وعناصر موقّتة وأصول محلية مبصومة وتعليقات
    وتصديرات. ترجع مجاميع مقاسة وقوائم صفوف سيئة
    وبصمة محتوى. ترفع ValueError على أشكال
    مشوّهة؛ الانتهاكات الدلالية تهبط في
    ``stats``."""
    if not str(title or "").strip():
        raise ValueError("htmltl title required")
    fps = _htmltl_num(fps, "fps")
    for name, value in (("scenes", scenes),
                        ("elements", elements),
                        ("assets", assets),
                        ("captions", captions),
                        ("exports", exports),
                        ("probes", probes)):
        if value is not None and not isinstance(
                value, list):
            raise ValueError("htmltl %s must be a list"
                             % name)
        if isinstance(value, list) and len(
                value) > HTMLTL_MAX_ITEMS:
            raise ValueError("htmltl %s too many"
                             % name)
    if not isinstance(page, dict):
        raise ValueError("htmltl page must be a dict")
    width = _htmltl_num(page.get("width", 0),
                        "page width")
    height = _htmltl_num(page.get("height", 0),
                         "page height")
    page_out = {
        "file": str(page.get("file") or ""),
        "hash": str(page.get("hash") or ""),
        "width": width, "height": height,
        "deterministic": bool(
            page.get("deterministic")),
        "uses_random": bool(page.get("uses_random")),
        "uses_wallclock": bool(
            page.get("uses_wallclock"))}
    bad_page = []
    if not page_out["file"] or not page_out["hash"]:
        bad_page.append("file/hash")
    if width <= 0 or height <= 0:
        bad_page.append("size")
    if not page_out["deterministic"] \
            or page_out["uses_random"] \
            or page_out["uses_wallclock"]:
        bad_page.append("deterministic")
    if page_out["file"].startswith(
            ("http://", "https://")):
        bad_page.append("remote")
    scene_rows = []
    bad_scenes = []
    duplicate_scenes = []
    short_scenes = []
    unlabelled = []
    seen = set()
    for row in scenes or []:
        if not isinstance(row, dict):
            raise ValueError(
                "htmltl scene must be a dict")
        start = round(_htmltl_num(
            row.get("start_s"), "scene start_s"), 6)
        end = round(_htmltl_num(
            row.get("end_s"), "scene end_s"), 6)
        sid = str(row.get("id") or "")
        copy = str(row.get("copy") or "")
        label = str(row.get("label") or "")
        if sid in seen:
            duplicate_scenes.append(sid)
        seen.add(sid)
        if not sid or end <= start or not copy:
            bad_scenes.append(sid or "?")
        if 0 < end - start < 1.0:
            short_scenes.append(sid)
        if not label:
            unlabelled.append(sid or "?")
        scene_rows.append({
            "id": sid, "label": label,
            "start_s": start, "end_s": end,
            "copy": copy})
    scene_rows.sort(key=lambda r: (r["start_s"],
                                   r["id"]))
    if duration_s is None:
        duration = max((r["end_s"]
                        for r in scene_rows),
                       default=0.0)
    else:
        duration = _htmltl_num(duration_s,
                               "duration_s")
    duration = round(duration, 6)
    tiling_bad = []
    cursor = 0.0
    for row in scene_rows:
        if abs(row["start_s"] - cursor) > 1e-6:
            tiling_bad.append(row["id"])
        cursor = max(cursor, row["end_s"])
    if scene_rows and abs(cursor - duration) > 1e-6:
        tiling_bad.append("end")
    bad_format = []
    if fps not in (24, 25, 30, 60):
        bad_format.append("fps")
    if duration <= 0:
        bad_format.append("duration")
    scene_by_id = {r["id"]: r for r in scene_rows}
    element_rows = []
    bad_elements = []
    duplicate_elements = []
    seen = set()
    for row in elements or []:
        if not isinstance(row, dict):
            raise ValueError(
                "htmltl element must be a dict")
        start = round(_htmltl_num(
            row.get("start_s"), "element start_s"), 6)
        end = round(_htmltl_num(
            row.get("end_s"), "element end_s"), 6)
        z = _htmltl_num(row.get("z", 0), "element z")
        eid = str(row.get("id") or "")
        scene = str(row.get("scene") or "")
        kind = str(row.get("kind") or "")
        animation = str(row.get("animation")
                        or "none")
        easing = str(row.get("easing") or "linear")
        label = str(row.get("label") or "")
        if eid in seen:
            duplicate_elements.append(eid)
        seen.add(eid)
        host = scene_by_id.get(scene)
        if not eid or end <= start or host is None \
                or kind not in HTMLTL_ELEMENT_KINDS \
                or animation not in HTMLTL_ANIMATIONS \
                or easing not in HTMLTL_EASINGS \
                or start < host["start_s"] - 1e-6 \
                or end > host["end_s"] + 1e-6:
            bad_elements.append(eid or "?")
        if not label:
            unlabelled.append(eid or "?")
        element_rows.append({
            "id": eid, "label": label,
            "scene": scene, "kind": kind,
            "start_s": start, "end_s": end,
            "z": z, "animation": animation,
            "easing": easing})
    z_clashes = []
    for i, a in enumerate(element_rows):
        for b in element_rows[i + 1:]:
            if a["z"] == b["z"] and a["start_s"] \
                    < b["end_s"] and b["start_s"] \
                    < a["end_s"]:
                z_clashes.append([a["id"], b["id"]])
    asset_rows = []
    bad_assets = []
    duplicate_assets = []
    seen = set()
    for row in assets or []:
        if not isinstance(row, dict):
            raise ValueError(
                "htmltl asset must be a dict")
        aid = str(row.get("id") or "")
        kind = str(row.get("kind") or "")
        src = str(row.get("src") or "")
        ahash = str(row.get("hash") or "")
        label = str(row.get("label") or "")
        if aid in seen:
            duplicate_assets.append(aid)
        seen.add(aid)
        if not aid or kind not in HTMLTL_ASSET_KINDS \
                or not src or not ahash \
                or src.startswith(
                    ("http://", "https://")):
            bad_assets.append(aid or "?")
        if not label:
            unlabelled.append(aid or "?")
        asset_rows.append({
            "id": aid, "label": label, "kind": kind,
            "src": src, "hash": ahash})
    has_text = any(r["kind"] == "text"
                   for r in element_rows)
    has_font = any(r["kind"] == "font"
                   for r in asset_rows)
    missing_font = has_text and not has_font
    caption_rows = []
    big_chunks = []
    fast_captions = []
    timeline_outside = []
    covered = 0.0
    for row in captions or []:
        if not isinstance(row, dict):
            raise ValueError(
                "htmltl caption must be a dict")
        start = round(_htmltl_num(
            row.get("start_s"), "caption start_s"), 6)
        end = round(_htmltl_num(
            row.get("end_s"), "caption end_s"), 6)
        text = str(row.get("text") or "")
        words = len(text.split())
        if words > 6 or len(text) > 42:
            big_chunks.append(text[:24])
        if end > start and words / (end - start) > 4:
            fast_captions.append(text[:24])
        if start < 0 or end > duration or end <= start:
            timeline_outside.append(text[:24])
        covered += max(0.0, min(end, duration)
                       - max(start, 0.0))
        caption_rows.append({
            "start_s": start, "end_s": end,
            "text": text})
    coverage = round(covered / duration, 6) \
        if duration > 0 else 0.0
    export_rows = []
    bad_exports = []
    fps_mismatch = []
    size_mismatch = []
    has_mp4 = False
    for row in exports or []:
        if not isinstance(row, dict):
            raise ValueError(
                "htmltl export must be a dict")
        e_fps = _htmltl_num(row.get("fps", fps),
                            "export fps")
        e_w = _htmltl_num(row.get("width", width),
                          "export width")
        e_h = _htmltl_num(row.get("height", height),
                          "export height")
        eid = str(row.get("id") or "")
        kind = str(row.get("kind") or "")
        if not eid or kind not in HTMLTL_EXPORT_KINDS:
            bad_exports.append(eid or "?")
        if kind == "mp4":
            has_mp4 = True
            if e_fps != fps:
                fps_mismatch.append(eid)
            if e_w != width or e_h != height:
                size_mismatch.append(eid)
        export_rows.append({
            "id": eid, "kind": kind, "fps": e_fps,
            "width": e_w, "height": e_h})
    probe_rows = []
    probe_unknown = []
    probe_mismatches = []
    for row in probes or []:
        if not isinstance(row, dict):
            raise ValueError(
                "htmltl probe must be a dict")
        t_s = round(_htmltl_num(row.get("t_s"),
                                "probe t_s"), 6)
        expect_scene = row.get("expect_scene")
        expect_element = row.get("expect_element")
        if t_s < 0 or t_s >= duration:
            probe_unknown.append(t_s)
            probe_rows.append({
                "t_s": t_s,
                "expect_scene": expect_scene,
                "expect_element": expect_element,
                "scene": None, "passed": False})
            continue
        state = _htmltl_state(
            {"scenes": scene_rows,
             "elements": element_rows,
             "captions": caption_rows,
             "fps": fps}, t_s)
        active_ids = [r["id"]
                      for r in state["elements"]]
        passed = (expect_scene is None
                  or state["scene"] == expect_scene) \
            and (expect_element is None
                 or expect_element in active_ids)
        if not passed:
            probe_mismatches.append(
                [t_s, expect_scene, state["scene"],
                 expect_element, active_ids])
        probe_rows.append({
            "t_s": t_s, "expect_scene": expect_scene,
            "expect_element": expect_element,
            "scene": state["scene"],
            "elements": active_ids,
            "passed": passed})
    stats = {
        "scenes": len(scene_rows),
        "elements": len(element_rows),
        "assets": len(asset_rows),
        "caption_coverage": coverage,
        "caption_chunks": len(caption_rows),
        "duration_s": duration,
        "no_scenes": not scene_rows,
        "no_elements": not element_rows,
        "bad_page": bad_page,
        "bad_scenes": bad_scenes,
        "duplicate_scenes": duplicate_scenes,
        "duplicate_elements": duplicate_elements,
        "duplicate_assets": duplicate_assets,
        "tiling_bad": tiling_bad,
        "short_scenes": short_scenes,
        "bad_elements": bad_elements,
        "z_clashes": z_clashes,
        "bad_assets": bad_assets,
        "missing_font": missing_font,
        "big_chunks": big_chunks,
        "fast_captions": fast_captions,
        "timeline_outside": timeline_outside,
        "bad_exports": bad_exports,
        "fps_mismatch": fps_mismatch,
        "size_mismatch": size_mismatch,
        "missing_mp4": not has_mp4,
        "bad_format": bad_format,
        "probe_unknown": probe_unknown,
        "probe_mismatches": probe_mismatches,
        "unlabelled": unlabelled,
    }
    stats["ship_ready"] = not any((
        stats["no_scenes"], stats["no_elements"],
        bad_page, bad_scenes, duplicate_scenes,
        duplicate_elements, duplicate_assets,
        tiling_bad, bad_elements, z_clashes,
        bad_assets, missing_font, big_chunks,
        timeline_outside, bad_exports,
        fps_mismatch, size_mismatch,
        stats["missing_mp4"], bad_format,
        probe_unknown, probe_mismatches,
        coverage < 0.5))
    req = {"title": str(title).strip(),
           "page": page_out,
           "scenes": scene_rows,
           "elements": element_rows,
           "assets": asset_rows,
           "captions": caption_rows,
           "exports": export_rows,
           "probes": probe_rows,
           "duration_s": duration, "fps": fps,
           "frames": int(round(duration * fps)),
           "stats": stats}
    req["sha256"] = hashlib.sha256(json.dumps(
        req, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return req


def htmltl_at(title, page, scenes, t_s, **kwargs):
    """حالة عند ``t_s``؛ خارج المدى يُرفض."""
    req = htmltl_compile(title, page, scenes,
                         **kwargs)
    t_s = _htmltl_num(t_s, "t_s")
    if t_s < 0 or t_s >= req["duration_s"]:
        raise ValueError(
            "htmltl t_s %r outside the piece" % (t_s,))
    return _htmltl_state(req, t_s)


def htmltl_png_bytes(title, page, scenes, **kwargs):
    """ورقة خط زمني مشاهد/عناصر بايتات PNG."""
    import io as _io
    from PIL import Image, ImageDraw
    req = htmltl_compile(title, page, scenes,
                         **kwargs)
    img = Image.new("RGB", (1100, 420), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 16),
              "htmltl %s: %s %dx%d"
              % (req["title"], req["page"]["file"],
                 req["page"]["width"],
                 req["page"]["height"]),
              fill=(240, 240, 245))
    total = max(req["duration_s"], 1e-9)
    colours = [(53, 165, 140), (233, 196, 106),
               (120, 160, 230), (220, 120, 140),
               (160, 220, 160), (200, 170, 240)]
    draw.text((30, 55), "scenes",
              fill=(200, 210, 230))
    draw.rectangle([150, 50, 760, 76],
                   fill=(52, 56, 72))
    for i, r in enumerate(req["scenes"]):
        x0 = 150 + 610 * r["start_s"] / total
        x1 = 150 + 610 * r["end_s"] / total
        draw.rectangle(
            [x0, 53, max(x1, x0 + 2), 73],
            fill=colours[i % len(colours)])
        draw.text((x0 + 3, 56), r["id"][:10],
                  fill=(20, 20, 28))
    draw.text((30, 95), "elements",
              fill=(200, 210, 230))
    draw.rectangle([150, 90, 760, 116],
                   fill=(52, 56, 72))
    for i, r in enumerate(req["elements"]):
        x0 = 150 + 610 * r["start_s"] / total
        x1 = 150 + 610 * r["end_s"] / total
        draw.rectangle(
            [x0, 93, max(x1, x0 + 2), 113],
            fill=colours[i % len(colours)])
    draw.text((30, 135), "captions",
              fill=(200, 210, 230))
    draw.rectangle([150, 130, 760, 156],
                   fill=(52, 56, 72))
    for r in req["captions"]:
        x0 = 150 + 610 * r["start_s"] / total
        x1 = 150 + 610 * r["end_s"] / total
        draw.rectangle([x0, 133, max(x1, x0 + 2), 153],
                       fill=(233, 196, 106))
    st = req["stats"]
    draw.text((30, 190),
              "deterministic %s scenes %d elements "
              "%d assets %d"
              % (req["page"]["deterministic"],
                 st["scenes"], st["elements"],
                 st["assets"]),
              fill=(180, 240, 200))
    draw.text((30, 220),
              "captions %.0f%% exports %s frames %d"
              % (100 * st["caption_coverage"],
                 ",".join("%s:%s" % (r["id"],
                                     r["kind"])
                          for r in req["exports"]),
                 req["frames"]),
              fill=(180, 240, 200))
    draw.text((30, 250),
              "copy %s"
              % " | ".join(r["copy"][:28]
                           for r in req["scenes"][:3]),
              fill=(200, 210, 230))
    draw.text((30, 380), "sha %s" % req["sha256"][:16],
              fill=(180, 240, 200))
    buffer = _io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def htmltl_svg_text(title, page, scenes, **kwargs):
    """أشرطة مشاهد/عناصر/تعليقات SVG."""
    req = htmltl_compile(title, page, scenes,
                         **kwargs)
    total = max(req["duration_s"], 1e-9)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="300">',
           '<rect width="1100" height="300" '
           'fill="#181820"/>']
    for i, (items, colour) in enumerate((
            (req["scenes"], "#35a58c"),
            (req["elements"], "#78a0e6"),
            (req["captions"], "#e9c46a"))):
        y = 40 + i * 50
        out.append(
            '<rect x="150" y="%d" width="610" '
            'height="30" fill="#343848"/>' % y)
        for r in items:
            x = 150 + 610 * r["start_s"] / total
            w = max(610 * (r["end_s"] - r["start_s"])
                    / total, 2)
            label = r.get("id") or r["text"][:12]
            out.append(
                '<rect x="%.1f" y="%d" width="%.1f" '
                'height="24" fill="%s"/>'
                % (x, y + 3, w, colour))
            out.append(
                '<text x="%.1f" y="%d" fill="#f0f0f5" '
                'font-size="11">%s</text>'
                % (x + 3, y + 18, label))
    st = req["stats"]
    out.append(
        '<text x="30" y="220" fill="#b4f0c8" '
        'font-size="13">htmltl %s: %d scenes, %d '
        'elements, %d assets, captions %.0f%%</text>'
        % (req["title"], st["scenes"],
           st["elements"], st["assets"],
           100 * st["caption_coverage"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def htmltl_chapters_text(title, page, scenes,
                         **kwargs):
    req = htmltl_compile(title, page, scenes,
                         **kwargs)
    lines = ["# htmltl chapters: %s" % req["title"]]
    for r in req["scenes"]:
        lines.append("%.3f %s %s"
                     % (r["start_s"], r["id"],
                        r["copy"]))
    return "\n".join(lines) + "\n"


def htmltl_manifest_text(title, page, scenes,
                         **kwargs):
    req = htmltl_compile(title, page, scenes,
                         **kwargs)
    st = req["stats"]
    lines = ["htmltl manifest: %s" % req["title"],
             "page: %s %dx%d deterministic %s"
             % (req["page"]["file"],
                req["page"]["width"],
                req["page"]["height"],
                req["page"]["deterministic"]),
             "scenes: %d elements: %d assets: %d"
             % (st["scenes"], st["elements"],
                st["assets"]),
             "sha256: %s" % req["sha256"]]
    for r in req["assets"]:
        lines.append("asset %s %s %s %s"
                     % (r["id"], r["kind"],
                        r["src"], r["hash"]))
    return "\n".join(lines) + "\n"


def htmltl_export_json_text(title, page, scenes,
                            **kwargs):
    req = htmltl_compile(title, page, scenes,
                         **kwargs)
    return json.dumps(req, indent=2,
                      sort_keys=True) + "\n"


def htmltl_export_csv_text(title, page, scenes,
                           **kwargs):
    req = htmltl_compile(title, page, scenes,
                         **kwargs)
    lines = ["id,kind,src,hash"]
    for r in req["assets"]:
        lines.append("%s,%s,%s,%s"
                     % (r["id"], r["kind"],
                        r["src"], r["hash"]))
    return "\n".join(lines) + "\n"


def _htmltl_kwargs(d):
    return {"duration_s": d.get("duration_s"),
            "fps": d.get("fps", 30),
            "elements": d.get("elements"),
            "assets": d.get("assets"),
            "captions": d.get("captions"),
            "exports": d.get("exports"),
            "probes": d.get("probes")}


def _htmltl_raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) \
        else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("htmltl-board-undeclared", "error",
            "page name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "") \
        .strip().lower()
    if licence != "contract-only":
        add("htmltl-licence", "error",
            "licence %r is not contract-only "
            "(clawnify/OpenMotion, MIT; HTML "
            "timeline contract; house pattern "
            "contract-only, host outside, "
            "no code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = htmltl_compile(
            d.get("title"), d.get("page"),
            d.get("scenes"), **_htmltl_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("htmltl-invalid-input", "error", str(exc),
            "declare a timeline the compiler "
            "can hold", "page")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"scenes": st["scenes"],
                 "elements": st["elements"],
                 "assets": st["assets"],
                 "caption_coverage":
                     st["caption_coverage"],
                 "probes_passed": sum(
                     1 for r in proof["probes"]
                     if r["passed"]),
                 "ship_ready": st["ship_ready"],
                 "sha256": proof["sha256"]}
        checks = [
            (st["no_scenes"] or st["no_elements"],
             "htmltl-empty",
             "scenes and elements must be "
             "declared",
             "declare scenes and elements",
             "scenes"),
            (st["bad_format"], "htmltl-format",
             "declared format %s is not sane"
             % (st["bad_format"],),
             "fps 24|25|30|60, positive duration",
             "scenes"),
            (st["bad_page"], "htmltl-page",
             "page problem %s (missing file/hash, "
             "bad size, non-deterministic, or "
             "remote source)" % (st["bad_page"],),
             "local hashed page, positive size, "
             "deterministic render", "page"),
            (st["bad_scenes"] or st["tiling_bad"]
             or st["duplicate_scenes"],
             "htmltl-scenes",
             "bad scene %s (missing copy), scenes "
             "do not tile %s, or duplicate "
             "scene %s"
             % (st["bad_scenes"], st["tiling_bad"],
                st["duplicate_scenes"]),
             "tiling scenes with copy each",
             "scenes"),
            (st["bad_elements"] or st["z_clashes"]
             or st["duplicate_elements"],
             "htmltl-elements",
             "bad element %s (unknown scene, bad "
             "kind/animation/easing, outside its "
             "scene), z clash %s, or duplicate "
             "element %s"
             % (st["bad_elements"],
                st["z_clashes"],
                st["duplicate_elements"]),
             "elements bound to known scenes, "
             "inside them, distinct z when "
             "overlapping", "elements"),
            (st["bad_assets"] or st["missing_font"]
             or st["duplicate_assets"],
             "htmltl-assets",
             "bad asset %s (remote URL, missing "
             "hash), missing font asset for text "
             "elements %s, or duplicate asset %s"
             % (st["bad_assets"],
                st["missing_font"],
                st["duplicate_assets"]),
             "local hashed assets; declare a "
             "font when text is used", "assets"),
            (st["big_chunks"],
             "htmltl-caption-chunk",
             "caption chunk over 6 words/42 "
             "chars: %s" % (st["big_chunks"],),
             "chunk captions for reading",
             "captions"),
            (st["bad_exports"] or st["fps_mismatch"]
             or st["size_mismatch"]
             or st["missing_mp4"],
             "htmltl-exports",
             "bad export %s, mp4 fps differs "
             "from piece fps %s, mp4 size "
             "differs from page %s, or required "
             "mp4 missing"
             % (st["bad_exports"],
                st["fps_mismatch"],
                st["size_mismatch"]),
             "export an mp4 at piece fps and "
             "page size", "totals"),
            (st["probe_unknown"],
             "htmltl-unknown-probe",
             "probe time outside the piece: %s"
             % (st["probe_unknown"],),
             "probe inside the piece", "scenes"),
            (st["probe_mismatches"],
             "htmltl-probe-mismatch",
             "probe scene/element differs: %s"
             % (st["probe_mismatches"],),
             "fix scenes/elements or the probe; "
             "evaluation is deterministic",
             "scenes"),
            (st["timeline_outside"],
             "htmltl-timeline-outside",
             "caption outside the %.3fs piece: %s"
             % (proof["duration_s"],
                st["timeline_outside"][:8]),
             "keep captions inside the piece",
             "captions"),
            (st["caption_coverage"] < 0.5,
             "htmltl-caption-coverage",
             "captions cover only %.0f%% of "
             "the piece"
             % (100 * st["caption_coverage"],),
             "caption at least half the piece",
             "captions"),
        ]
        for hit, code, message, fix, stage in checks:
            if hit:
                add(code, "error", message, fix, stage)
        warnings = [
            (st["short_scenes"], "htmltl-short-scene",
             "scene(s) under one second: %s"
             % (st["short_scenes"],),
             "give each scene a readable beat",
             "scenes"),
            (st["unlabelled"], "htmltl-unlabelled",
             "unlabelled scene/element/asset %s"
             % (st["unlabelled"],),
             "label every scene, element "
             "and asset", "scenes"),
            (st["fast_captions"],
             "htmltl-fast-caption",
             "caption(s) over 4 words/s: %s"
             % (st["fast_captions"],),
             "slow captions to reading speed",
             "captions"),
        ]
        for hit, code, message, fix, stage in warnings:
            if hit:
                add(code, "warning", message, fix, stage)
        if complete:
            if rendered != proof:
                add("htmltl-rendered-mismatch",
                    "error",
                    "rendered htmltl compile "
                    "differs from htmltl_compile "
                    "output",
                    "ship htmltl_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed") \
        if isinstance(d, dict) else "completed"
    if status not in HTMLTL_STATUSES:
        add("htmltl-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("htmltl-output-failed", "error",
            "htmltl marked failed",
            "recompile the timeline; do not ship",
            "declared")
    return findings, complete, verified, facts


def _htmltl_apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        'htmltl', raw, accepted, errors_first=True)


def _htmltl_evaluate(d):
    return _gate_evaluate(_htmltl_raw_findings,
                          _htmltl_apply_accepted, d)


def _htmltl_normalise(d):
    return _gate_normalise(
        d, 'htmltl',
        ('board', 'licence', 'title', 'page',
         'scenes'),
        _htmltl_kwargs)


def htmltl_plan(d):
    """تخطّط بوابة htmltl. ``d`` هي {"board":
    {"name"}, "licence": "contract-only", "title",
    "page", "scenes", "duration_s", "fps",
    "elements", "assets", "captions", "exports",
    "probes", "rendered": <htmltl_compile output>,
    "status", "accepted": [...]}. الجاهزية تحتاج
    صفر أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("htmltl", _htmltl_normalise,
                      _htmltl_evaluate, d)


def htmltl_check(plan):
    """تتحقق من قاموس :func:`htmltl_plan`؛
    النتائج تُشتق من جديد ولا تُوثق."""
    return _gate_check("htmltl", "an",
                       _htmltl_evaluate,
                       htmltl_coverage, plan)


def htmltl_report(plan):
    """نتيجة البوابة + عدّات لكل كود لفيلم واحد."""
    return _gate_report(htmltl_check, htmltl_text,
                        plan)


def htmltl_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة."""
    return _gate_text("htmltl", htmltl_check, plan)


def htmltl_coverage():
    """ضمانات htmltl السبع، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تجمّع وتقيّم
    عقد الخط الزمني HTML المعلن بنفسها (صفحة،
    مشاهد، عناصر موقّتة، أصول محلية مبصومة،
    تصيير حتمي، تعليقات)؛ مضيف OpenMotion
    (MIT، عقد فقط) ومتصفحه ومصيّره يبقون خارجًا."""
    return _gate_coverage(
        HTMLTL_GUARANTEES,
        [('declared', 'covered',
          'page, contract-only licence'),
         ('page', 'covered',
          'local hashed page, deterministic'),
         ('scenes', 'covered',
          'tiling scenes with copy'),
         ('elements', 'covered',
          'timed elements bound to scenes'),
         ('assets', 'covered',
          'local hashed assets, font declared'),
         ('captions', 'covered',
          'bounded chunks, coverage measured'),
         ('totals', 'covered',
          'mp4 export at fps/size, probes')])


def _handler(payload):
    """حكم film.htmltl على حزمة معلنة.

    بحمولة فيها title وpage وscenes بلا rendered
    يُجمَّع العقد هنا أولًا (mode: "measure")؛ بلا
    مخرج تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("htmltl needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("page") is None \
                or bundle.get("scenes") is None:
            raise ValueError(
                "htmltl needs rendered, or "
                "title+page+scenes")
        bundle["rendered"] = htmltl_compile(
            bundle["title"], bundle["page"],
            bundle["scenes"], **_htmltl_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = htmltl_report(htmltl_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة عقد الخط الزمني HTML: صفحة محلية "
        "بملف وبصمة ومقاس وحتمية معلنة بلا "
        "عشوائية ولا ساعة حائط ولا مصدر بعيد، "
        "ومشاهد تبلط القطعة بنص لكل مشهد، "
        "وعناصر موقّتة مرتبطة بمشاهد معروفة "
        "بنوع وحركة وتخفيف وعمق z داخل مشهدها "
        "بلا تصادم z، وأصول محلية مبصومة وخط "
        "عند وجود نص، وتعليقات تغطي القطعة، "
        "ومجسات مشهد وعنصر عند زمن تتحقق ضد "
        "المحسوب، وورقة PNG وأشرطة SVG وفصول "
        "وبيان وتصدير JSON وCSV قبل الشحن "
        "(htmltl HTML timeline page scenes timed "
        "elements local assets deterministic "
        "render captions probes ship auditable "
        "OpenMotion HyperFrames)",
        "board{name}, licence, title, page, "
        "scenes, duration_s?, fps?, elements?, "
        "assets?, captions?, exports?, probes?, "
        "rendered? | title+page+scenes, accepted?"),
}
