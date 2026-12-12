"""
بوابة عقد مجموعة مشاهد بأسلوب Manim يستطيع وكيل
التحقق منها دون مشاهدة الفيديو (film.gxinspect).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``gxinspect`` في القلم الحي: نموذج ManimGX
(Academa؛ مصدر MIT موثّق ببحث ويب 2026-12-12 كما
دوّنها القلم، وعجلاته الأصلية GPL-3.0-or-later
بسبب x264 المضمّن فإعادة توزيع تلك العجلات
ثنائيًا غير مدّعاة هنا أبدًا) — واجهة مشاهد
بأسلوب Manim على نواة سريعة وأمر فحص ينتج لوحات
قصة وفحوص تخطيط ثنائية الأبعاد فيتحقق وكيل من
التخطيط دون مشاهدة فيديو، ومزامنة سرد بخطوط
say()، وخلط ثنائي وثلاثي الأبعاد في قطعة واحدة.
هنا تُعاد حسابات تخطيط المشاهد/الأجسام (صناديق
وتداخل زوجي وهوامش آمنة وحجم نص وتباين) وأزمنة
إطارات لوحة القصة وبصمات مصغراتها وتوقيت السرد
وكلماته بالدقيقة وأعداد إطارات الخط الزمني وسرعة
التصيير وعقد الرخصة/التوزيع محليًا، وتُصيَّر
لوحة القصة محليًا. مُصيِّر GPU المضيف يبقى
خارجًا؛ التصيير معلن محلي غير مدفوع. لا كود ولا
نص مضمّن، ولا يُدّعى أن المضيف شُغّل، ولا كود
GPL مضمّن. (بحث gxinspect في ملفات .md بمجلد
القلم لم يجد توثيقًا إضافيًا؛ التوثيق المعتمد
هنا هو ما دوّنه القلم في وحدة البوابة نفسها.)

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل؛ بحث gxinspect في white_rose لم يجد
شيئًا): ``film.silkmesh`` صورة طبقات تتشوه
وتُصدَّر 60 إطارًا؛ gxinspect تحكم أن مجموعة
مشاهد معلنة قابلة للفحص — تخطيط ولوحة قصة وسرد
كلها قابلة للتحقق من البيانات وحدها.

- :func:`gxinspect_overlap` تداخل صندوقين معاد.
- :func:`gxinspect_scene_hash` بصمة مشهد معادة.
- :func:`gxinspect_model_hash` بصمة نموذج معادة.
- :func:`gxinspect_thumbnail_hash` بصمة مصغرة معادة.
- :func:`gxinspect_scene_rows` صفوف مشاهد معادة.
- :func:`gxinspect_narration_rows` صفوف سرد معادة.
- :func:`gxinspect_compile` تجميع الجلسة وحكمها.
- :func:`gxinspect_png_bytes` لوحة القصة.
- :func:`gxinspect_svg_text` ملخص SVG.
- :func:`gxinspect_manifest_text` بيان المشاهد.
- :func:`gxinspect_export_json_text` تصدير JSON.
- :func:`gxinspect_export_csv_text` تصدير CSV.
- :func:`gxinspect_demo_bundle` حزمة العرض الواقعية.
البوابة ``gxinspect_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, scenes,
session, width, height, rendered, status,
accepted} بعشر ضمانات. الإعفاءات بكود دقيق + سبب.
الفحص مربوط بمصنع ``gate_check_fn`` المشترك،
ومساعدا العدد والبصمة مربوطان بالمشترك (طيّ
تدقيق 210). تحذير واحد خاص بالوردة: مجموعة بلا
مشهد ثلاثي الأبعاد صريح تجعل مسار 3D غير مُختبَر
فتحذّر (القلم لا تحذير عنده؛ موثّق، ولا يغيّر
حقائق الإثبات الجيدة/السيئة).

حد صريح: مضيف ManimGX (مصدر MIT وعجلات
GPL-3.0-or-later كما دوّنها القلم، عقد فقط)
ومُصيِّر GPU واعتماداته تبقى خارجًا، ولا إعادة
توزيع ثنائية للعجلات؛ البوابة تحسب وتصيّر
وتحكم هنا محليًا.
"""
import csv
import hashlib
import io
import json

from .gate_report import gate_plan as _gate_plan
from .gate_report import \
    gate_check_fn as _gate_check_fn
from .gate_report import gate_report_fn as _gate_report_fn
from .gate_report import \
    gate_coverage as _gate_coverage
from .gate_report import \
    gate_num_finite_named as _gate_num_finite_named
from .gate_report import gate_hash as _gate_hash

CAPABILITY = "film.gxinspect"

GXINSPECT_GUARANTEES = (
    ("declared", "title and contract-only licence declared; "
     "a claimed non-contract licence blocks"),
    ("scenes", "at least three scenes with unique names, "
     "positive durations, 2d/3d/mixed dimensions and at "
     "least one mixed or 3d scene"),
    ("objects", "every scene holds at least two uniquely "
     "named objects whose boxes stay in frame and overlap "
     "at most 25% of the smaller area, recomputed"),
    ("layout", "inspect pass recomputed per object: safe "
     "margin 0.04, text font_size at least 18 and "
     "contrast_ratio at least 4.5"),
    ("storyboard", "one board frame per scene, frame time "
     "inside its scene, thumbnail hash recomputes"),
    ("narration", "say() lines inside the total duration, "
     "sorted and non-overlapping, 90-220 words per minute "
     "recomputed from word count and line duration"),
    ("timeline", "scene durations sum to the declared "
     "total, fps in 24/25/30/60, total frames recompute"),
    ("render", "local unpaid backend, no paid or cloud "
     "render, speed claim recomputes as frames per second "
     "from render_seconds"),
    ("licence", "permissive source licence; GPL wheels "
     "mean source-only distribution, binary redistribution "
     "blocks; model hash recomputes"),
    ("ship", "the compile is shipped verbatim and hashed"))
GXINSPECT_STATUSES = ("completed", "failed")
GXINSPECT_MAX_ITEMS = 65536
GXINSPECT_LICENCES = ("MIT", "Apache-2.0", "BSD-3-Clause",
                      "BSD-2-Clause", "free")
GXINSPECT_DIMENSIONS = ("2d", "3d", "mixed")
GXINSPECT_KINDS = ("text", "shape", "image", "model3d",
                   "chart", "icon")
GXINSPECT_FPS = (24, 25, 30, 60)
GXINSPECT_MARGIN = 0.04
GXINSPECT_MAX_OVERLAP = 0.25
GXINSPECT_DISTRIBUTIONS = ("source-only", "binary")


_gxinspect_num = _gate_num_finite_named
_gxinspect_hash = _gate_hash

def _gxinspect_bbox(obj):
    """Normalised (x0, y0, x1, y1) floats or None."""
    raw = obj.get("bbox") if isinstance(obj, dict) else obj
    if not isinstance(raw, (list, tuple)) or len(raw) != 4:
        return None
    try:
        return tuple(_gxinspect_num(v, "bbox") for v in raw)
    except (ValueError, TypeError):
        return None


def gxinspect_overlap(a, b):
    """Overlap of two boxes (bbox lists or object dicts) as
    a fraction of the smaller box's area, 0.0-1.0."""
    ba, bb = _gxinspect_bbox(a), _gxinspect_bbox(b)
    if ba is None or bb is None:
        return 0.0
    ix = max(0.0, min(ba[2], bb[2]) - max(ba[0], bb[0]))
    iy = max(0.0, min(ba[3], bb[3]) - max(ba[1], bb[1]))
    area_a = max(0.0, ba[2] - ba[0]) * max(0.0, ba[3] - ba[1])
    area_b = max(0.0, bb[2] - bb[0]) * max(0.0, bb[3] - bb[1])
    smaller = min(area_a, area_b)
    if smaller <= 0:
        return 0.0
    return (ix * iy) / smaller


def gxinspect_scene_hash(scene):
    sc = scene if isinstance(scene, dict) else {}
    return _gxinspect_hash({k: sc.get(k) for k in
                  ("name", "duration_s", "dimension",
                   "objects")})


def gxinspect_model_hash(title, scenes):
    return _gxinspect_hash({"title": str(title or ""),
                  "scenes": [gxinspect_scene_hash(s)
                             for s in scenes or []]})


def gxinspect_thumbnail_hash(scene, time_s):
    """Recomputed storyboard thumbnail hash for one scene
    at one in-scene time."""
    return _gxinspect_hash({"scene": gxinspect_scene_hash(scene),
                  "time_s": time_s})


def _gxinspect_layout_ok(obj):
    """Recomputed inspect pass for one object."""
    box = _gxinspect_bbox(obj)
    if box is None:
        return False
    m = GXINSPECT_MARGIN
    if box[0] < m or box[1] < m or box[2] > 1.0 - m \
            or box[3] > 1.0 - m:
        return False
    if str(obj.get("kind") or "") == "text":
        try:
            if _gxinspect_num(obj.get("font_size"), "font_size") < 18:
                return False
            if _gxinspect_num(obj.get("contrast_ratio"),
                    "contrast_ratio") < 4.5:
                return False
        except (ValueError, TypeError):
            return False
    elif obj.get("contrast_ratio") is not None:
        try:
            if _gxinspect_num(obj.get("contrast_ratio"),
                    "contrast_ratio") < 4.5:
                return False
        except (ValueError, TypeError):
            return False
    return True


def gxinspect_scene_rows(scenes):
    rows = []
    for sc in scenes or []:
        if not isinstance(sc, dict):
            continue
        objects = [o for o in sc.get("objects") or []
                   if isinstance(o, dict)]
        worst = 0.0
        for i in range(len(objects)):
            for j in range(i + 1, len(objects)):
                worst = max(worst, gxinspect_overlap(
                    objects[i], objects[j]))
        rows.append({
            "name": str(sc.get("name") or ""),
            "duration_s": sc.get("duration_s"),
            "dimension": str(sc.get("dimension") or ""),
            "objects": len(objects),
            "layout_pass": sum(1 for o in objects
                               if _gxinspect_layout_ok(o)),
            "max_overlap": round(worst, 6),
            "hash": gxinspect_scene_hash(sc)})
    return rows


def gxinspect_narration_rows(session):
    """Recomputed say() rows: word count and words per
    minute per narration line."""
    se = session if isinstance(session, dict) else {}
    out = []
    for line in se.get("narration") or []:
        if not isinstance(line, dict):
            continue
        words = len(str(line.get("text") or "").split())
        try:
            start = _gxinspect_num(line.get("start_s"), "start_s")
            end = _gxinspect_num(line.get("end_s"), "end_s")
        except (ValueError, TypeError):
            start, end = 0.0, 0.0
        span = end - start
        out.append({"start_s": start, "end_s": end,
                    "words": words,
                    "wpm": round(words * 60.0 / span, 3)
                    if span > 0 else 0.0})
    return out


def gxinspect_compile(title, scenes, session=None,
                      width=540, height=960):
    """Compile one gxinspect session: scenes, objects,
    layout inspect, storyboard, narration, timeline,
    render and licence/distribution."""
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    if not isinstance(scenes, list) or not scenes:
        raise ValueError("scenes must be a non-empty list")
    if len(scenes) > GXINSPECT_MAX_ITEMS:
        raise ValueError("too many scenes")
    width = int(_gxinspect_num(width, "width"))
    height = int(_gxinspect_num(height, "height"))
    if width < 90 or height < 160 \
            or abs(width * 16 - height * 9) > 16:
        raise ValueError("frame must be 9:16, at least 90x160")
    se = session if isinstance(session, dict) else {}
    scene_dicts = [s for s in scenes if isinstance(s, dict)]
    rows = gxinspect_scene_rows(scenes)

    scenes_p, objects_p, layout_p = [], [], []
    names = [r["name"] for r in rows]
    if len(rows) < 3 or len(rows) != len(scenes) \
            or not all(names) \
            or len(names) != len(set(names)):
        scenes_p.append("bad-scenes")
    total = 0.0
    for sc, row in zip(scene_dicts, rows):
        try:
            duration = _gxinspect_num(sc.get("duration_s"), "duration")
            if duration <= 0:
                raise ValueError("duration must be positive")
            total += duration
        except (ValueError, TypeError):
            scenes_p.append("bad-duration:" + row["name"])
        if row["dimension"] not in GXINSPECT_DIMENSIONS:
            scenes_p.append("bad-dimension:" + row["name"])
        objects = [o for o in sc.get("objects") or []
                   if isinstance(o, dict)]
        onames = [str(o.get("name") or "") for o in objects]
        if len(objects) < 2 or not all(onames) \
                or len(onames) != len(set(onames)):
            objects_p.append("bad-objects:" + row["name"])
        for obj in objects:
            oname = str(obj.get("name") or "")
            if str(obj.get("kind") or "") \
                    not in GXINSPECT_KINDS:
                objects_p.append(
                    "bad-kind:%s/%s" % (row["name"], oname))
            box = _gxinspect_bbox(obj)
            if box is None or not (0.0 <= box[0] < box[2] <= 1.0
                                   and 0.0 <= box[1] < box[3]
                                   <= 1.0):
                objects_p.append(
                    "bbox-out-of-frame:%s/%s"
                    % (row["name"], oname))
            if not _gxinspect_layout_ok(obj):
                layout_p.append(
                    "layout-fail:%s/%s" % (row["name"], oname))
        for i in range(len(objects)):
            for j in range(i + 1, len(objects)):
                if gxinspect_overlap(objects[i], objects[j]) \
                        > GXINSPECT_MAX_OVERLAP:
                    objects_p.append(
                        "overlap:%s/%s+%s"
                        % (row["name"],
                           str(objects[i].get("name") or ""),
                           str(objects[j].get("name") or "")))
    if not any(r["dimension"] in ("mixed", "3d") for r in rows):
        scenes_p.append("no-mixed-or-3d-scene")

    board = [b for b in se.get("storyboard") or []
             if isinstance(b, dict)]
    storyboard_p = []
    by_name = {str(s.get("name") or ""): s
               for s in scene_dicts}
    board_names = [str(b.get("scene") or "") for b in board]
    if sorted(board_names) != sorted(names):
        storyboard_p.append("storyboard-not-one-per-scene")
    for frame in board:
        sname = str(frame.get("scene") or "")
        scene = by_name.get(sname)
        if scene is None:
            continue
        try:
            at = _gxinspect_num(frame.get("time_s"), "time_s")
            duration = _gxinspect_num(scene.get("duration_s"), "duration")
            in_scene = 0.0 <= at <= duration
        except (ValueError, TypeError):
            at, in_scene = None, False
        if not in_scene:
            storyboard_p.append("frame-outside-scene:" + sname)
        elif str(frame.get("thumbnail_sha256") or "") != \
                gxinspect_thumbnail_hash(scene, frame.get("time_s")):
            storyboard_p.append("thumbnail-hash-mismatch:"
                                + sname)

    narration = [n for n in se.get("narration") or []
                 if isinstance(n, dict)]
    narration_p = []
    if not narration:
        narration_p.append("no-narration")
    prev_end = None
    for line, nrow in zip(narration,
                          gxinspect_narration_rows(se)):
        if not str(line.get("text") or "").strip():
            narration_p.append("empty-say-line")
        if not (0.0 <= nrow["start_s"] < nrow["end_s"] <= total):
            narration_p.append("say-outside-total")
        if prev_end is not None and nrow["start_s"] < prev_end:
            narration_p.append("say-lines-overlap-or-unsorted")
        prev_end = nrow["end_s"]
        if not 90.0 <= nrow["wpm"] <= 220.0:
            narration_p.append("say-wpm-out-of-range")

    timeline = se.get("timeline") \
        if isinstance(se.get("timeline"), dict) else {}
    timeline_p = []
    try:
        fps = _gxinspect_num(timeline.get("fps"), "fps")
        declared_total = _gxinspect_num(timeline.get("total_duration_s"),
                              "total_duration_s")
        frames = int(_gxinspect_num(timeline.get("total_frames"),
                          "total_frames"))
        timeline_ok = fps in GXINSPECT_FPS \
            and abs(declared_total - total) < 1e-6 \
            and frames == int(round(total * fps))
    except (ValueError, TypeError):
        fps, frames, timeline_ok = 0, 0, False
    if not timeline_ok:
        timeline_p.append("bad-timeline")

    render = se.get("render") \
        if isinstance(se.get("render"), dict) else {}
    render_p = []
    if str(render.get("backend") or "") != "local" \
            or render.get("local") is not True \
            or render.get("paid") or render.get("cloud"):
        render_p.append("render-not-local-unpaid")
    try:
        seconds = _gxinspect_num(render.get("render_seconds"),
                       "render_seconds")
        claim = _gxinspect_num(render.get("frames_per_second"),
                     "frames_per_second")
        speed = frames / seconds if seconds > 0 else 0.0
        speed_ok = seconds > 0 and claim > 0 and speed > 0 \
            and abs(claim - speed) <= max(0.5, speed * 0.01)
    except (ValueError, TypeError):
        seconds, speed, speed_ok = 0.0, 0.0, False
    if not speed_ok:
        render_p.append("render-speed-claim-mismatch")

    licence = se.get("licence") \
        if isinstance(se.get("licence"), dict) else {}
    licence_p = []
    if str(licence.get("source_licence") or "") \
            not in GXINSPECT_LICENCES:
        licence_p.append("bad-source-licence")
    distribution = str(licence.get("distribution") or "")
    if distribution not in GXINSPECT_DISTRIBUTIONS:
        licence_p.append("bad-distribution")
    if licence.get("wheels_gpl") is True \
            and distribution != "source-only":
        licence_p.append("gpl-wheels-binary-redistribution")
    if not isinstance(licence.get("wheels_gpl"), bool):
        licence_p.append("wheels-gpl-undeclared")
    if str(se.get("model_sha256") or "") != \
            gxinspect_model_hash(title, scenes):
        licence_p.append("model-hash-mismatch")

    problems = {"scenes": sorted(set(scenes_p)),
                "objects": sorted(set(objects_p)),
                "layout": sorted(set(layout_p)),
                "storyboard": sorted(set(storyboard_p)),
                "narration": sorted(set(narration_p)),
                "timeline": sorted(set(timeline_p)),
                "render": sorted(set(render_p)),
                "licence": sorted(set(licence_p))}
    narration_rows = gxinspect_narration_rows(se)
    stats = {"scenes": len(rows),
             "objects": sum(r["objects"] for r in rows),
             "layout_pass": sum(r["layout_pass"] for r in rows),
             "max_overlap": max([r["max_overlap"] for r in rows]
                                or [0.0]),
             "storyboard_frames": len(board),
             "narration_lines": len(narration_rows),
             "narration_words": sum(r["words"]
                                    for r in narration_rows),
             "duration_s": round(total, 6),
             "fps": fps, "frames": frames,
             "render_fps": round(speed, 3),
             "problems": problems,
             "inspect_ready": not any(problems.values())}
    body = {"kind": "gxinspect-compile", "title": str(title),
            "width": width, "height": height,
            "scenes": scenes, "session": se,
            "scene_rows": rows,
            "narration_rows": narration_rows,
            "stats": stats}
    body["render_sha256"] = hashlib.sha256(
        gxinspect_png_bytes(title, scenes, session, width,
                            height, _compiled=body)).hexdigest()
    body["sha256"] = _gxinspect_hash(body)
    return body


def gxinspect_png_bytes(title, scenes, session=None,
                        width=540, height=960, _compiled=None):
    """Render the storyboard board locally: one panel per
    scene with its object boxes drawn to scale, so layout
    is verifiable from the board alone."""
    from PIL import Image, ImageDraw
    body = _compiled or gxinspect_compile(
        title, scenes, session, width, height)
    img = Image.new("RGB", (720, 900), (14, 18, 24))
    draw = ImageDraw.Draw(img)
    draw.text((20, 14), "gxinspect %s" % body["title"],
              fill=(255, 255, 255))
    scene_dicts = [s for s in body["scenes"]
                   if isinstance(s, dict)][:6]
    for i, sc in enumerate(scene_dicts):
        px = 20 + (i % 2) * 350
        py = 48 + (i // 2) * 240
        pw, ph = 330, 200
        draw.rectangle([px, py, px + pw, py + ph],
                       fill=(24, 34, 48),
                       outline=(240, 240, 240))
        draw.text((px + 8, py + 6),
                   "%s %s %ss" % (sc.get("name"),
                                  sc.get("dimension"),
                                  sc.get("duration_s")),
                   fill=(255, 255, 255))
        for obj in sc.get("objects") or []:
            if not isinstance(obj, dict):
                continue
            box = _gxinspect_bbox(obj)
            if box is None:
                continue
            x0 = px + 8 + box[0] * (pw - 16)
            y0 = py + 28 + box[1] * (ph - 40)
            x1 = px + 8 + box[2] * (pw - 16)
            y1 = py + 28 + box[3] * (ph - 40)
            ok = _gxinspect_layout_ok(obj)
            draw.rectangle(
                [x0, y0, x1, y1],
                fill=(38, 92, 70) if ok else (120, 40, 40),
                outline=(235, 245, 255))
            draw.text((x0 + 3, y0 + 3),
                      str(obj.get("name") or "")[:18],
                      fill=(255, 255, 255))
    st = body["stats"]
    draw.text((20, 790),
              "scenes %d objects %d layout_pass %d/%d"
              % (st["scenes"], st["objects"],
                 st["layout_pass"], st["objects"]),
              fill=(255, 220, 120))
    draw.text((20, 820),
              "frames %d fps %s render_fps %s words %d"
              % (st["frames"], st["fps"], st["render_fps"],
                 st["narration_words"]),
              fill=(160, 255, 200))
    draw.text((20, 850), "inspect_ready %s"
              % st["inspect_ready"], fill=(255, 255, 255))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _gxinspect_args(d):
    return (d.get("title"), d.get("scenes"),
            d.get("session"),
            d.get("width", 540), d.get("height", 960))


def gxinspect_svg_text(title, scenes, session=None, **kw):
    proof = gxinspect_compile(title, scenes, session, **kw)
    bars = []
    for i, row in enumerate(proof["scene_rows"]):
        bars.append(
            '<rect x="20" y="%d" width="%d" height="18" '
            'fill="#1d3a52"/><text x="20" y="%d" '
            'font-size="13">%s %s objects %d pass %d</text>'
            % (30 + i * 30,
               min(600, int(float(row["duration_s"] or 0)
                            * 60)),
               44 + i * 30, row["name"], row["dimension"],
               row["objects"], row["layout_pass"]))
    return ('<svg xmlns="http://www.w3.org/2000/svg" '
            'width="640" height="%d">%s<text x="20" y="%d" '
            'font-size="14">scenes %d ready %s</text></svg>'
            % (70 + 30 * len(bars), "".join(bars),
               60 + 30 * len(bars), proof["stats"]["scenes"],
               proof["stats"]["inspect_ready"]))


def gxinspect_manifest_text(title, scenes, session=None, **kw):
    proof = gxinspect_compile(title, scenes, session, **kw)
    st = proof["stats"]
    lines = ["gxinspect %s" % title,
             "scenes %d objects %d layout_pass %d"
             % (st["scenes"], st["objects"], st["layout_pass"]),
             "frames %d fps %s render_fps %s words %d"
             % (st["frames"], st["fps"], st["render_fps"],
                st["narration_words"]),
             "ready %s render %s sha256 %s"
             % (st["inspect_ready"], proof["render_sha256"],
                proof["sha256"])]
    return "\n".join(lines) + "\n"


def gxinspect_export_json_text(title, scenes, session=None,
                               **kw):
    return json.dumps(gxinspect_compile(
        title, scenes, session, **kw),
        indent=2, sort_keys=True) + "\n"


def gxinspect_export_csv_text(title, scenes, session=None,
                              **kw):
    proof = gxinspect_compile(title, scenes, session, **kw)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["name", "dimension", "duration_s",
                     "objects", "layout_pass", "max_overlap"])
    for row in proof["scene_rows"]:
        writer.writerow([row["name"], row["dimension"],
                         row["duration_s"], row["objects"],
                         row["layout_pass"],
                         row["max_overlap"]])
    return buf.getvalue()


def _gxinspect_raw_findings(d):
    findings = []

    def add(code, severity, message, hint,
            guarantee="declared"):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("gxinspect-invalid-input", "error",
            "gxinspect bundle must be a dict",
            "declare a gxinspect bundle")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("gxinspect-board-undeclared", "error",
            "gxinspect name not declared",
            "declare board {name}")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("gxinspect-licence", "error",
            "licence %r is not contract-only "
            "(ManimGX by Academa, MIT source verified "
            "2026-12-12, native wheels GPL-3.0-or-later via "
            "bundled x264; inspect storyboards, 2D layout "
            "checks, say() narration, 2D+3D mixing; house "
            "pattern contract-only, host GPU renderer "
            "outside, no code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = gxinspect_compile(*_gxinspect_args(d))
    except (ValueError, TypeError) as exc:
        add("gxinspect-invalid-input", "error", str(exc),
            "declare scenes the compiler can hold")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"scenes": st["scenes"],
                 "objects": st["objects"],
                 "layout_pass": st["layout_pass"],
                 "frames": st["frames"],
                 "duration_s": st["duration_s"],
                 "narration_words": st["narration_words"],
                 "inspect_ready": st["inspect_ready"]}
        labels = {
            "scenes": ("gxinspect-scenes",
                       "three-plus unique scenes, positive "
                       "durations, a mixed or 3d scene"),
            "objects": ("gxinspect-objects",
                        "two-plus in-frame objects per "
                        "scene, overlap at most 25%"),
            "layout": ("gxinspect-layout",
                       "safe margin 0.04, text at least "
                       "18pt and 4.5 contrast"),
            "storyboard": ("gxinspect-storyboard",
                           "one in-scene board frame per "
                           "scene, thumbnail hash recomputed"),
            "narration": ("gxinspect-narration",
                          "say() lines sorted, inside the "
                          "total, 90-220 wpm"),
            "timeline": ("gxinspect-timeline",
                         "durations sum to total, fps in "
                         "24/25/30/60, frames recomputed"),
            "render": ("gxinspect-render",
                       "local unpaid backend, speed claim "
                       "recomputed from render_seconds"),
            "licence": ("gxinspect-licence-contract",
                        "permissive source licence, GPL "
                        "wheels source-only, model hash "
                        "recomputed")}
        for key, (code, fix) in labels.items():
            if st["problems"][key]:
                add(code, "error",
                    "%s problems %s"
                    % (key, st["problems"][key]),
                    fix, key)
        scene_rows = d.get("scenes") \
            if isinstance(d.get("scenes"), list) else []
        if scene_rows and not any(
                isinstance(s, dict)
                and str(s.get("dimension") or "") == "3d"
                for s in scene_rows):
            add("gxinspect-no-3d-scene", "warning",
                "scene set carries no explicit 3d "
                "scene; the 3d path is untested",
                "add a 3d scene or accept the "
                "2d/mixed-only set", "scenes")
        if complete:
            if rendered != proof:
                add("gxinspect-rendered-mismatch", "error",
                    "rendered gxinspect compile differs from "
                    "gxinspect_compile output",
                    "ship gxinspect_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in GXINSPECT_STATUSES:
        add("gxinspect-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed")
    elif status == "failed":
        add("gxinspect-output-failed", "error",
            "gxinspect marked failed",
            "re-inspect the scenes; do not ship")
    return findings, complete, verified, facts


def _gxinspect_evaluate(d):
    raw, complete, verified, facts = _gxinspect_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "gxinspect-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without "
                            "a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "gxinspect-accept-unknown-code",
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



def _gxinspect_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("gxinspect bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "scenes",
            "session")}
    out.update({"width": d.get("width", 540),
                "height": d.get("height", 960),
                "rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def gxinspect_plan(d):
    """تخطّط بوابة gxinspect: board/licence/title/scenes/session +
    width/height/rendered/status/accepted. الجاهزية
    تحتاج صفر أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("gxinspect", _gxinspect_normalise,
                      _gxinspect_evaluate, d)


gxinspect_check = _gate_check_fn(
    "gxinspect", "a", _gxinspect_evaluate,
    "gxinspect_coverage",
    doc="تتحقق من قاموس :func:`gxinspect_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


gxinspect_report = _gate_report_fn(
    "gxinspect", gxinspect_check,
    doc="نتيجة البوابة + عدّات لكل كود.")


def gxinspect_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة gxinspect
    الخاصة (الكود ثم الشدة بين قوسين)."""
    result = gxinspect_check(plan)
    lines = ["gxinspect: %d error(s), %d warning(s), "
             "gxinspect_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["gxinspect_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"], f["severity"],
                                      f["message"]))
    return "\n".join(lines)


def gxinspect_coverage():
    """ضمانات gxinspect العشر، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تعيد الحساب
    بنفسها (مشاهد فريدة بمدد موجبة وبعد mixed أو
    3d، أجسام داخل الإطار بتداخل 25% على الأكثر،
    هامش آمن ونص وتباين، لوحة قصة ببصمات مصغرات
    معادة، سرد مرتب 90-220 كلمة بالدقيقة، خط
    زمني بإطارات معادة، تصيير محلي بسرعة معادة،
    رخصة مصدر متساهلة وتوزيع مصدر فقط مع عجلات
    GPL وبصمة معادة)؛ مُصيِّر GPU المضيف
    واعتماداته (مصدر MIT وعجلات GPL-3.0-or-later
    كما دوّنها القلم، عقد فقط) تبقى خارجًا."""
    return _gate_coverage(GXINSPECT_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in GXINSPECT_GUARANTEES])


def _handler(payload):
    """حكم film.gxinspect على حزمة معلنة.

    بحمولة فيها title وscenes بلا rendered يُجمَّع
    العقد هنا أولًا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("gxinspect needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("scenes") is None:
            raise ValueError(
                "gxinspect needs rendered, or "
                "title+scenes")
        bundle["rendered"] = gxinspect_compile(
            bundle["title"], bundle["scenes"],
            bundle.get("session"),
            bundle.get("width", 540),
            bundle.get("height", 960))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = gxinspect_report(gxinspect_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة عقد مجموعة مشاهد بأسلوب Manim قابلة للفحص دون مشاهدة الفيديو: ثلاثة مشاهد على الأقل بأسماء فريدة ومدد موجبة وأبعاد 2d و3d وmixed ومشهد mixed أو 3d على الأقل، وكل مشهد جسمان على الأقل بأسماء فريدة صناديقهما داخل الإطار وتداخلهما 25% على الأكثر من المساحة الأصغر معاد حسابه، وفحص تخطيط معاد لكل جسم هامش آمن 0.04 ونص بخط 18 على الأقل وتباين 4.5 على الأقل، وإطار لوحة قصة لكل مشهد زمنه داخل مشهده وبصمة مصغرته معاد حسابها، وخطوط say داخل المدة الكلية مرتبة غير متداخلة 90-220 كلمة بالدقيقة معاد حسابها من عدد الكلمات ومدة الخط، ومدد المشاهد تجمع للكلية ومعدل في 24 و25 و30 و60 وإطارات كلية معاد حسابها، وخلفية محلية غير مدفوعة بلا تصيير مدفوع أو سحابي وادعاء سرعة معاد حسابه إطارات بالثانية من ثواني التصيير، ورخصة مصدر متساهلة وعجلات GPL تعني توزيع مصدر فقط وإعادة التوزيع الثنائية تحظر وبصمة نموذج معاد حسابها، والتجميع يُشحن حرفيًا مبصومًا ولوحة PNG وSVG وبيان وتصدير JSON وCSV قبل الشحن (gxinspect manim scenes objects layout storyboard narration timeline render licence ship auditable)',
        'board{name}, licence, title, scenes, session?, width?, height?, rendered? | title+scenes, accepted?'),
}

def gxinspect_demo_bundle():
    """Realistic demo: an Arabic dua explainer, four scenes
    (2d hook, mixed verse, 3d meaning, mixed closing),
    inspected end to end without watching video."""
    def text(name, box, size=32):
        return {"name": name, "kind": "text", "bbox": box,
                "font_size": size, "contrast_ratio": 7.0}

    scenes = [
        {"name": "hook", "duration_s": 4.0,
         "dimension": "2d",
         "objects": [
             text("title", [0.08, 0.08, 0.92, 0.24], 44),
             {"name": "crescent", "kind": "shape",
              "bbox": [0.35, 0.34, 0.65, 0.58]},
             text("caption", [0.08, 0.70, 0.92, 0.86], 28)]},
        {"name": "verse", "duration_s": 5.0,
         "dimension": "mixed",
         "objects": [
             text("calligraphy", [0.08, 0.08, 0.92, 0.30], 40),
             {"name": "lantern3d", "kind": "model3d",
              "bbox": [0.30, 0.40, 0.70, 0.66]},
             text("gloss", [0.08, 0.76, 0.92, 0.90], 24)]},
        {"name": "meaning", "duration_s": 5.0,
         "dimension": "3d",
         "objects": [
             {"name": "dome3d", "kind": "model3d",
              "bbox": [0.18, 0.10, 0.82, 0.48]},
             {"name": "stars", "kind": "shape",
              "bbox": [0.08, 0.56, 0.44, 0.72]},
             text("meaning-line", [0.08, 0.78, 0.92, 0.92],
                  26)]},
        {"name": "closing", "duration_s": 4.0,
         "dimension": "mixed",
         "objects": [
             text("dua-line", [0.08, 0.12, 0.92, 0.34], 36),
             {"name": "hands", "kind": "icon",
              "bbox": [0.32, 0.44, 0.68, 0.68]},
             text("handle", [0.08, 0.78, 0.92, 0.90], 22)]}]
    session = {
        "storyboard": [
            {"scene": sc["name"],
             "time_s": sc["duration_s"] / 2.0,
             "thumbnail_sha256": gxinspect_thumbnail_hash(
                 sc, sc["duration_s"] / 2.0)}
            for sc in scenes],
        "narration": [
            {"text": "اللهم ارزقنا قلبا مطمئنا بذكرك "
                     "ونورا يهدينا في كل خطوة",
             "start_s": 0.0, "end_s": 4.0},
            {"text": "وافتح لنا أبواب رحمتك واغفر ذنوبنا "
                     "واستر عيوبنا واجبر خواطرنا يا كريم",
             "start_s": 4.0, "end_s": 9.0},
            {"text": "واجعل هذا اليوم بداية خير وبركة "
                     "وسعة في الرزق والعمر",
             "start_s": 9.0, "end_s": 14.0},
            {"text": "آمين يا رب العالمين وصل اللهم "
                     "على سيدنا محمد",
             "start_s": 14.0, "end_s": 18.0}],
        "timeline": {"fps": 30, "total_duration_s": 18.0,
                     "total_frames": 540},
        "render": {"backend": "local", "local": True,
                   "paid": False, "cloud": False,
                   "render_seconds": 27.0,
                   "frames_per_second": 20.0},
        "licence": {"source_licence": "MIT",
                    "wheels_gpl": True,
                    "distribution": "source-only"},
        "model_sha256": gxinspect_model_hash(
            "gxinspect-dua-explainer", scenes)}
    bundle = {"board": {"name": "gxinspect-dua-explainer"},
              "licence": "contract-only",
              "title": "gxinspect-dua-explainer",
              "scenes": scenes, "session": session}
    bundle["rendered"] = gxinspect_compile(
        bundle["title"], scenes, session)
    return bundle
