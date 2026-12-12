"""بوابة عقد الشوريل المُصيَّر بالكود حتميًا
(film.showreel).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من
دراسة بوابة ``showreel`` في القلم الحي: مصدر
صفحة/مشهد محلي فقط مبصوم وحتمي (deterministic
صحيحة وuses_random وuses_wall_clock وremote_fetch
كلها باطلة — لا عشوائية ولا ساعة حائط ولا جلب
بعيد، فالمصدر نفسه يُصيِّر الإطارات نفسها)
وأصول فريدة محلية مبصومة وأصل بعيد يحجب،
ومشاهد تبلط القطعة من الطرف للطرف محاذاة
للإطارات عند fps ولكل منها نص شاشة معلن
ومشهد بلا وسم يحذّر، ونقاط تحقق فريدة مصنفة
script/theme/outline/storyboard/copy (الأولى
الثلاث على الأقل) كلها معتمدة ومعتمدة قبل
الالتقاط، وبيان التقاط إطارات يثبت كل إطار:
عدد الملتقط يساوي المدة × المعدل والمؤشرات
متجاورة 0..N-1 (مديات معلنة تغطي الكل أو
مداخل لكل إطار) وكل زمن بحث يساوي frame/fps
حتميًا وعرض/ارتفاع منفذ العرض ومقياس الجهاز
معلنة ومقاس التصدير يطابق المنفذ × المقياس
وإطار ساقط أو مكرر يحجب، وتعليقات داخل
مشهدها المسمى بقطع محدودة تغطي نصف القطعة
على الأقل، وتصدير MP4 مبصوم بنسبة
9:16/16:9/1:1 بمقاس يطابقها والمنفذ × المقياس
وإطارات تحقق تساوي المدة × المعدل وبصمة
مطابقة، ومجسّات {t_s, expect_scene} تتحقق ضد
الحالة المحسوبة وحالة أي زمن حتمية ومُجزّأة.
نموذج ConardLi/garden-skills مدروس منها (MIT
موثقة ببحث ويب 2026-12-12 كما دوّنها القلم؛
مهارات وكيل بنقاط تحقق وإصدارات zip مثبتة
ببصمة SHA-256 ومهارة motion-showreel تُصيِّر
فيديو قصيرًا من كود يُلتقط إطارًا بإطار
بمتصفح بلا رأس ويُرمَّز بـffmpeg؛ عقد فقط،
المضيف والمتصفح والمُرمِّز خارجًا) — لا كود
ولا نص مضمّن، ولا يُدّعى أن المضيف أو متصفحه
أو مُرمِّزه شُغّلا.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل؛ بحث showreel وgarden في white_rose لم
يجد شيئًا): ``film.htmltl`` خط زمني HTML،
و``film.codeframe`` إطارات كود،
و``film.framecap`` التقاط إطارات،
و``film.demoreel`` ريل سيناريو؛ لا شيء قبلها
جمّع مصدر صفحة/مشهد محليًا مبصومًا بلا
عشوائية/ساعة/بعيد مع نقاط تحقق معتمدة قبل
الالتقاط وبيان التقاط إطارات (مؤشرات متجاورة،
بحث frame/fps، منفذ × مقياس = مقاس التصدير،
ساقط/مكرر يحجب) في بوابة واحدة.

- :func:`showreel_compile` تجميع العقد.
- :func:`showreel_at` حالة القطعة عند زمن.
- :func:`showreel_png_bytes` ورقة مشاهد PNG.
- :func:`showreel_svg_text` أشرطة مشاهد SVG.
- :func:`showreel_chapters_text` فصول المشاهد.
- :func:`showreel_manifest_text` بيان الشوريل.
- :func:`showreel_export_json_text` تصدير JSON.
- :func:`showreel_export_csv_text` تصدير CSV.
- البوابة ``showreel_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, source, scenes, capture, checkpoints,
  assets, exports, verification, captions,
  probes, duration_s, fps, rendered, status,
  accepted} بسبع ضمانات. الإعفاءات بكود دقيق
  + سبب. الفحص مربوط بمصنع ``gate_check_fn``
  المشترك (تدقيق القلم 198).

حد صريح: مضيف ConardLi/garden-skills (MIT كما
دوّنها القلم، عقد فقط) ومتصفحه ومُرمِّزه يبقون
خارجًا؛ البوابة تجمّع وتقيّم وتحكم هنا محليًا.
"""

from .gate_report import gate_plan as _gate_plan
from .gate_report import \
    gate_check_fn as _gate_check_fn
from .gate_report import gate_report_fn as _gate_report_fn
from .gate_report import gate_text_fn as _gate_text_fn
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

CAPABILITY = "film.showreel"

SHOWREEL_GUARANTEES = (
    ("declared", "title and contract-only licence are declared; a claimed non-contract licence blocks"),
    ("source", "the page/scene source is local-only and hashed, deterministic true with uses_random/uses_wall_clock/remote_fetch all false (no random, no wall clock, no remote input -- the same source renders the same frames); assets are unique, local-only and hashed, a remote asset blocks"),
    ("scenes", "scenes tile the piece end to end frame-aligned at fps, each with declared on-screen copy; an unlabelled scene warns"),
    ("capture", "the frame capture manifest proves every frame: captured frame_count equals duration times fps, frame indices are contiguous 0..N-1 (declared ranges covering all, or per-frame entries), each seek time equals frame/fps deterministically, viewport width/height and device scale are declared and the export size matches viewport times scale, dropped or duplicated frames block"),
    ("checkpoints", "checkpoints are unique and kinded script/theme/outline (at least those three), every one approved and approved_before_capture true; an unapproved or late checkpoint blocks capture"),
    ("captions", "captions sit inside their named scene, bounded chunks cover at least half the piece"),
    ("ship", "hashed mp4 export at aspect 9:16/16:9/1:1 sized to the ratio and to viewport times device scale, verification frames equal duration times fps with matching hash; probes {t_s, expect_scene} verify state, showreel_at deterministic and hashed, out-of-range refused; report, sheet, SVG, manifest and export JSON/CSV compiled deterministically and hashed"),
)
SHOWREEL_STATUSES = ("completed", "failed")
SHOWREEL_MAX_ITEMS = 65536
SHOWREEL_CHECKPOINT_KINDS = ("script", "theme", "outline",
                             "storyboard", "copy")
SHOWREEL_REQUIRED_CHECKPOINTS = ("script", "theme", "outline")
SHOWREEL_ASPECTS = {"9:16": (9, 16), "16:9": (16, 9), "1:1": (1, 1)}


def _showreel_num(value, what):
    what = "showreel " + what
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)):
        raise ValueError(
            "%s must be a finite number" % what)
    out = float(value)
    if out != out or out in (float("inf"),
                             float("-inf")):
        raise ValueError(
            "%s must be a finite number" % what)
    return out


def _showreel_sha(value):
    import re as _re
    return bool(_re.fullmatch(r"[0-9a-f]{64}", str(value or "")))


def _showreel_state(req, t_s):
    import hashlib as _hashlib
    import json as _json
    scene = next((r for r in req["scenes"]
                  if r["start_s"] <= t_s < r["end_s"]), None)
    caption = next((r["text"] for r in req["captions"]
                    if r["start_s"] <= t_s < r["end_s"]), None)
    frame = int(t_s * req["fps"])
    state = {"t_s": round(t_s, 6), "frame": frame,
             "seek_s": round(frame / req["fps"], 6),
             "scene": scene["id"] if scene else None,
             "label": scene["label"] if scene else None,
             "copy": scene["copy"] if scene else None,
             "caption": caption}
    state["sha256"] = _hashlib.sha256(_json.dumps(
        state, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return state


def showreel_compile(title, source, scenes, capture,
                     checkpoints=None, assets=None, exports=None,
                     verification=None, captions=None, probes=None,
                     duration_s=None, fps=24):
    """تجمّع عقد شوريل مُصيَّر بالكود حتميًا: مصدر
    صفحة/مشهد محلي مبصوم بلا عشوائية/ساعة/بعيد،
    ومشاهد تبلط القطعة بنص شاشة، ونقاط تحقق
    معتمدة قبل الالتقاط، وبيان التقاط إطارات
    (مؤشرات متجاورة، بحث frame/fps، منفذ ×
    مقياس = مقاس التصدير، بلا ساقط/مكرر)، وأصول
    محلية مبصومة، وتعليقات محدودة، وتصدير MP4
    مبصوم، وتحقق ومجسّات. ترفع ValueError على
    أشكال مشوهة؛ والمخالفات الدلالية تهبط في
    ``stats``."""
    import hashlib as _hashlib
    import json as _json
    if not str(title or "").strip():
        raise ValueError("showreel title required")
    fps = _showreel_num(fps, "fps")
    if fps <= 0:
        raise ValueError("showreel fps must be positive")
    for name, value in (("scenes", scenes),
                        ("checkpoints", checkpoints),
                        ("assets", assets), ("exports", exports),
                        ("captions", captions), ("probes", probes)):
        if value is not None and not isinstance(value, list):
            raise ValueError("showreel %s must be a list" % name)
        if isinstance(value, list) and len(value) > SHOWREEL_MAX_ITEMS:
            raise ValueError("showreel %s too large" % name)
    bad_source, nondeterministic = [], []
    source_row = None
    if not isinstance(source, dict):
        bad_source.append("source")
    else:
        if not str(source.get("id") or "").strip() \
                or not _showreel_sha(source.get("sha256")) \
                or source.get("local_only") is not True:
            bad_source.append(str(source.get("id") or "source"))
        if source.get("deterministic") is not True \
                or source.get("uses_random") is not False \
                or source.get("uses_wall_clock") is not False \
                or source.get("remote_fetch") is not False:
            nondeterministic.append(str(source.get("id") or "source"))
        source_row = {"id": str(source.get("id") or ""),
                      "sha256": source.get("sha256"),
                      "local_only": source.get("local_only") is True,
                      "deterministic":
                          source.get("deterministic") is True,
                      "uses_random": source.get("uses_random") is True,
                      "uses_wall_clock":
                          source.get("uses_wall_clock") is True,
                      "remote_fetch":
                          source.get("remote_fetch") is True}
    scene_rows, bad_scenes, duplicate_scenes = [], [], []
    unlabelled, unaligned = [], []
    seen = set()
    for row in scenes or []:
        try:
            start = _showreel_num(row.get("start_s"), "scene start_s")
            end = _showreel_num(row.get("end_s"), "scene end_s")
        except Exception:
            bad_scenes.append(str(row.get("id"))
                              if isinstance(row, dict)
                              else repr(row)); continue
        if not isinstance(row, dict) \
                or not str(row.get("id") or "").strip() \
                or end <= start or start < 0 \
                or not str(row.get("copy") or "").strip():
            bad_scenes.append(str(row.get("id"))
                              if isinstance(row, dict)
                              else repr(row)); continue
        if row["id"] in seen:
            duplicate_scenes.append(row["id"]); continue
        seen.add(row["id"])
        if abs(start * fps - round(start * fps)) > 1e-6 \
                or abs(end * fps - round(end * fps)) > 1e-6:
            unaligned.append(row["id"])
        if not str(row.get("label") or "").strip():
            unlabelled.append(row["id"])
        scene_rows.append({"id": row["id"], "start_s": start,
                           "end_s": end,
                           "label": str(row.get("label") or ""),
                           "copy": str(row["copy"]).strip()})
    scene_rows.sort(key=lambda r: r["start_s"])
    duration = max([r["end_s"] for r in scene_rows], default=0.0)
    if duration <= 0:
        raise ValueError("showreel duration_s must be positive")
    bad_duration = []
    if duration_s is not None and abs(_showreel_num(duration_s,
                                                    "duration_s")
                                      - duration) > 1e-6:
        bad_duration.append("duration_s")
    tiling = []
    cursor_s = 0.0
    for r in scene_rows:
        if abs(r["start_s"] - cursor_s) > 1e-6:
            tiling.append(r["id"])
        cursor_s = r["end_s"]
    if scene_rows and abs(cursor_s - duration) > 1e-6:
        tiling.append("end")
    frames = int(round(duration * fps))
    checkpoint_rows, bad_checkpoints = {}, []
    duplicate_checkpoints, unapproved, late_checkpoints = [], [], []
    for row in checkpoints or []:
        if not isinstance(row, dict) \
                or not str(row.get("id") or "").strip() \
                or row.get("kind") not in SHOWREEL_CHECKPOINT_KINDS \
                or not isinstance(row.get("approved"), bool) \
                or not isinstance(row.get("approved_before_capture"),
                                  bool):
            bad_checkpoints.append(str(row.get("id"))
                                   if isinstance(row, dict)
                                   else repr(row)); continue
        if row["id"] in checkpoint_rows:
            duplicate_checkpoints.append(row["id"]); continue
        if row["approved"] is not True:
            unapproved.append(row["id"])
        if row["approved_before_capture"] is not True:
            late_checkpoints.append(row["id"])
        checkpoint_rows[row["id"]] = {
            "id": row["id"], "kind": row["kind"],
            "approved": row["approved"],
            "approved_before_capture":
                row["approved_before_capture"]}
    checkpoint_kinds = sorted({r["kind"]
                               for r in checkpoint_rows.values()})
    missing_checkpoints = [k for k in SHOWREEL_REQUIRED_CHECKPOINTS
                           if k not in checkpoint_kinds]
    asset_rows, bad_assets, duplicate_assets, remote_assets = {}, [], [], []
    for row in assets or []:
        if not isinstance(row, dict) \
                or not str(row.get("id") or "").strip() \
                or not _showreel_sha(row.get("sha256")):
            bad_assets.append(str(row.get("id"))
                              if isinstance(row, dict)
                              else repr(row)); continue
        if row["id"] in asset_rows:
            duplicate_assets.append(row["id"]); continue
        if row.get("local_only") is not True \
                or row.get("remote") is not False \
                or str(row.get("url") or "").strip():
            remote_assets.append(row["id"])
        asset_rows[row["id"]] = {
            "id": row["id"], "sha256": row["sha256"],
            "local_only": row.get("local_only") is True,
            "remote": row.get("remote") is True}
    if not asset_rows:
        bad_assets.append("assets")
    bad_capture, frame_gaps, bad_seek = [], [], []
    dropped, duplicated = [], []
    capture_row = None
    viewport_w = viewport_h = scale = None
    if not isinstance(capture, dict):
        bad_capture.append("capture")
    else:
        try:
            viewport_w = _showreel_num(capture.get("viewport_width"),
                                       "viewport_width")
            viewport_h = _showreel_num(capture.get("viewport_height"),
                                       "viewport_height")
            scale = _showreel_num(capture.get("device_scale"),
                                  "device_scale")
        except Exception:
            viewport_w = viewport_h = scale = None
        if not viewport_w or viewport_w <= 0 \
                or not viewport_h or viewport_h <= 0 \
                or not scale or scale <= 0 \
                or capture.get("frame_count") != frames:
            bad_capture.append("capture")
        if capture.get("dropped_frames") not in (0, None) \
                or (isinstance(capture.get("dropped_frames"), bool)):
            dropped.append("capture")
        if capture.get("duplicated_frames") not in (0, None) \
                or (isinstance(capture.get("duplicated_frames"), bool)):
            duplicated.append("capture")
        ranges = capture.get("frame_ranges")
        entries = capture.get("frames")
        if isinstance(entries, list) and entries:
            indices = []
            for entry in entries:
                if not isinstance(entry, dict) \
                        or not isinstance(entry.get("index"), int) \
                        or isinstance(entry.get("index"), bool):
                    frame_gaps.append(repr(entry)); continue
                indices.append(entry["index"])
                try:
                    seek = _showreel_num(entry.get("seek_s"), "seek_s")
                except Exception:
                    seek = None
                if seek is None or abs(seek - entry["index"] / fps) > 1e-6:
                    bad_seek.append(entry["index"])
            if sorted(indices) != list(range(frames)):
                if len(set(indices)) != len(indices):
                    duplicated.append("frames")
                frame_gaps.append("frames")
            ranges_row = [{"start": 0, "end": frames - 1}] \
                if sorted(indices) == list(range(frames)) else []
        elif isinstance(ranges, list) and ranges:
            ranges_row = []
            cursor = 0
            for row in ranges:
                if not isinstance(row, dict) \
                        or not isinstance(row.get("start"), int) \
                        or isinstance(row.get("start"), bool) \
                        or not isinstance(row.get("end"), int) \
                        or isinstance(row.get("end"), bool) \
                        or row["end"] < row["start"]:
                    frame_gaps.append(repr(row)); continue
                if row["start"] != cursor:
                    frame_gaps.append([cursor, row["start"]])
                    if row["start"] < cursor:
                        duplicated.append([cursor, row["start"]])
                cursor = max(cursor, row["end"] + 1)
                ranges_row.append({"start": row["start"],
                                   "end": row["end"],
                                   "seek_start_s":
                                       round(row["start"] / fps, 6),
                                   "seek_end_s":
                                       round(row["end"] / fps, 6)})
            if cursor != frames:
                frame_gaps.append([cursor, frames])
            if capture.get("seek") not in (None, "frame/fps"):
                bad_seek.append(str(capture.get("seek")))
        else:
            ranges_row = []
            frame_gaps.append("frame_ranges")
        capture_row = {"viewport_width": viewport_w,
                       "viewport_height": viewport_h,
                       "device_scale": scale,
                       "frame_count": capture.get("frame_count"),
                       "frame_ranges": ranges_row,
                       "dropped_frames":
                           capture.get("dropped_frames") or 0,
                       "duplicated_frames":
                           capture.get("duplicated_frames") or 0,
                       "seek": "frame/fps"}
    export_rows, bad_exports, export_size_mismatch = [], [], []
    for row in exports or []:
        aspect = row.get("aspect") if isinstance(row, dict) else None
        width = row.get("width") if isinstance(row, dict) else None
        height = row.get("height") if isinstance(row, dict) else None
        ratio_ok = aspect in SHOWREEL_ASPECTS \
            and isinstance(width, int) and not isinstance(width, bool) \
            and isinstance(height, int) \
            and not isinstance(height, bool) \
            and width > 0 and height > 0 \
            and abs(width * SHOWREEL_ASPECTS[aspect][1]
                    - height * SHOWREEL_ASPECTS[aspect][0]) \
            <= max(SHOWREEL_ASPECTS[aspect])
        if not isinstance(row, dict) or row.get("kind") != "mp4" \
                or not _showreel_sha(row.get("sha256")) or not ratio_ok:
            bad_exports.append(str(row.get("kind"))
                               if isinstance(row, dict)
                               else repr(row)); continue
        if viewport_w and viewport_h and scale \
                and (abs(width - viewport_w * scale) > 1e-6
                     or abs(height - viewport_h * scale) > 1e-6):
            export_size_mismatch.append(aspect)
        export_rows.append({"kind": "mp4", "sha256": row["sha256"],
                            "aspect": aspect, "width": width,
                            "height": height})
    mp4 = export_rows[0] if export_rows else None
    bad_verification = []
    if not isinstance(verification, dict) \
            or not verification.get("verified") \
            or verification.get("frames") != frames or mp4 is None \
            or verification.get("sha256") != mp4["sha256"]:
        bad_verification.append("verification")
    by_id = {r["id"]: r for r in scene_rows}
    caption_rows, big_chunks, fast_captions = [], [], []
    caption_outside = []
    covered = 0.0
    for row in captions or []:
        if not isinstance(row, dict):
            caption_outside.append(repr(row)); continue
        try:
            start = _showreel_num(row.get("start_s"), "caption start_s")
            end = _showreel_num(row.get("end_s"), "caption end_s")
        except Exception:
            caption_outside.append(str(row.get("text"))); continue
        text = str(row.get("text") or "")
        scene = by_id.get(row.get("scene"))
        if end <= start or start < 0 or end > duration \
                or not text.strip() or scene is None \
                or start < scene["start_s"] - 1e-9 \
                or end > scene["end_s"] + 1e-9:
            caption_outside.append(text[:24]); continue
        if len(text) > 42:
            big_chunks.append(text[:24])
        if len(text.split()) / max(end - start, 1e-9) > 4:
            fast_captions.append(text[:24])
        covered += end - start
        caption_rows.append({"start_s": start, "end_s": end,
                             "text": text, "scene": scene["id"]})
    coverage = min(covered / duration, 1.0) if duration else 0.0
    probe_rows, probe_unknown, probe_mismatches = [], [], []
    for row in probes or []:
        if not isinstance(row, dict):
            probe_unknown.append(repr(row)); continue
        try:
            t_s = _showreel_num(row.get("t_s"), "probe t_s")
        except Exception:
            probe_unknown.append(str(row.get("t_s"))); continue
        if t_s < 0 or t_s >= duration:
            probe_unknown.append(str(t_s)); continue
        state = _showreel_state(
            {"scenes": scene_rows, "captions": caption_rows,
             "fps": fps}, t_s)
        passed = (row.get("expect_scene") is None
                  or row["expect_scene"] == state["scene"])
        if not passed:
            probe_mismatches.append([t_s, row.get("expect_scene"),
                                     state["scene"]])
        probe_rows.append({"t_s": t_s,
                           "expect_scene": row.get("expect_scene"),
                           "scene": state["scene"],
                           "frame": state["frame"],
                           "seek_s": state["seek_s"],
                           "passed": passed})
    stats = {"scenes": len(scene_rows),
             "checkpoints": len(checkpoint_rows),
             "checkpoint_kinds": checkpoint_kinds,
             "assets": len(asset_rows),
             "viewport": [viewport_w, viewport_h],
             "device_scale": scale,
             "export_size": [mp4["width"], mp4["height"]]
             if mp4 else None,
             "captured_frames":
                 capture_row["frame_count"] if capture_row else None,
             "aspect": mp4["aspect"] if mp4 else None,
             "caption_coverage": coverage,
             "caption_chunks": len(caption_rows),
             "duration_s": duration,
             "bad_source": bad_source,
             "nondeterministic": nondeterministic,
             "bad_scenes": bad_scenes,
             "duplicate_scenes": duplicate_scenes,
             "unaligned": unaligned, "tiling": tiling,
             "bad_duration": bad_duration,
             "bad_checkpoints": bad_checkpoints,
             "duplicate_checkpoints": duplicate_checkpoints,
             "missing_checkpoints": missing_checkpoints,
             "unapproved_checkpoints": unapproved,
             "late_checkpoints": late_checkpoints,
             "bad_assets": bad_assets,
             "duplicate_assets": duplicate_assets,
             "remote_assets": remote_assets,
             "bad_capture": bad_capture, "frame_gaps": frame_gaps,
             "bad_seek": bad_seek, "dropped_frames": dropped,
             "duplicated_frames": duplicated,
             "bad_exports": bad_exports,
             "export_size_mismatch": export_size_mismatch,
             "missing_mp4": mp4 is None,
             "bad_verification": bad_verification,
             "big_chunks": big_chunks,
             "fast_captions": fast_captions,
             "caption_outside": caption_outside,
             "probe_unknown": probe_unknown,
             "probe_mismatches": probe_mismatches,
             "unlabelled": unlabelled}
    stats["ship_ready"] = not any((bad_source, nondeterministic,
        bad_scenes, duplicate_scenes, unaligned, tiling, bad_duration,
        bad_checkpoints, duplicate_checkpoints, missing_checkpoints,
        unapproved, late_checkpoints, bad_assets, duplicate_assets,
        remote_assets, bad_capture, frame_gaps, bad_seek, dropped,
        duplicated, bad_exports, export_size_mismatch,
        stats["missing_mp4"], bad_verification, big_chunks,
        caption_outside, probe_unknown, probe_mismatches,
        coverage < 0.5))
    req = {"title": str(title).strip(), "source": source_row,
           "scenes": scene_rows, "capture": capture_row,
           "checkpoints": [checkpoint_rows[k]
                           for k in sorted(checkpoint_rows)],
           "assets": [asset_rows[k] for k in sorted(asset_rows)],
           "exports": export_rows,
           "verification": verification
           if isinstance(verification, dict) else None,
           "captions": caption_rows, "probes": probe_rows,
           "duration_s": duration, "fps": fps, "frames": frames,
           "stats": stats}
    req["sha256"] = _hashlib.sha256(_json.dumps(
        req, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return req


def showreel_at(title, source, scenes, capture, t_s, **kwargs):
    """حالة القطعة عند ``t_s``؛ خارج المدى مرفوض."""
    req = showreel_compile(title, source, scenes, capture, **kwargs)
    t_s = _showreel_num(t_s, "t_s")
    if t_s < 0 or t_s >= req["duration_s"]:
        raise ValueError("showreel t_s %r outside the piece" % (t_s,))
    return _showreel_state(req, t_s)


def showreel_png_bytes(title, source, scenes, capture, **kwargs):
    """ورقة مشاهد/التقاط/تعليقات PNG."""
    import io as _io
    from PIL import Image, ImageDraw
    req = showreel_compile(title, source, scenes, capture, **kwargs)
    img = Image.new("RGB", (1100, 420), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 16), "showreel %s" % req["title"][:52],
              fill=(240, 240, 245))
    total = max(req["duration_s"], 1e-9)
    colours = [(53, 165, 140), (233, 196, 106), (120, 160, 230),
               (220, 120, 140)]
    rows = (("scenes", [(r["start_s"], r["end_s"], r["id"])
                        for r in req["scenes"]], 50),
            ("checkpoints",
             [(i * total / max(len(req["checkpoints"]), 1),
               (i + 1) * total / max(len(req["checkpoints"]), 1),
               r["kind"]) for i, r in enumerate(req["checkpoints"])],
             100),
            ("captions", [(r["start_s"], r["end_s"], r["text"])
                          for r in req["captions"]], 150))
    for label, items, y in rows:
        draw.text((30, y + 5), label, fill=(200, 210, 230))
        draw.rectangle([150, y, 760, y + 26], fill=(52, 56, 72))
        for i, (start, end, name) in enumerate(items):
            x0 = 150 + 610 * start / total
            x1 = 150 + 610 * end / total
            draw.rectangle([x0, y + 3, max(x1, x0 + 2), y + 23],
                           fill=colours[i % len(colours)])
            if x1 - x0 > 45:
                draw.text((x0 + 3, y + 6), str(name)[:12],
                          fill=(20, 20, 28))
    st = req["stats"]
    draw.text((30, 210), "scenes %d checkpoints %d assets %d"
              % (st["scenes"], st["checkpoints"], st["assets"]),
              fill=(180, 240, 200))
    draw.text((30, 240), "viewport %sx%s scale %s export %s"
              % (st["viewport"][0], st["viewport"][1],
                 st["device_scale"], st["export_size"]),
              fill=(180, 240, 200))
    draw.text((30, 270), "aspect %s frames %d captions %.0f%%"
              % (st["aspect"], req["frames"],
                 100 * st["caption_coverage"]),
              fill=(180, 240, 200))
    draw.text((30, 380), "sha %s" % req["sha256"][:16],
              fill=(180, 240, 200))
    buffer = _io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def showreel_svg_text(title, source, scenes, capture, **kwargs):
    req = showreel_compile(title, source, scenes, capture, **kwargs)
    total = max(req["duration_s"], 1e-9)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1100" '
           'height="300">',
           '<rect width="1100" height="300" fill="#181820"/>']
    rows = (([(r["start_s"], r["end_s"], r["id"])
              for r in req["scenes"]], "#35a58c"),
            ([(r["start_s"], r["end_s"], r["text"][:12])
              for r in req["captions"]], "#e9c46a"))
    for i, (items, colour) in enumerate(rows):
        y = 40 + i * 50
        out.append('<rect x="150" y="%d" width="610" height="30" '
                   'fill="#343848"/>' % y)
        for start, end, name in items:
            x = 150 + 610 * start / total
            w = max(610 * (end - start) / total, 2)
            out.append('<rect x="%.1f" y="%d" width="%.1f" height="24" '
                       'fill="%s"/>' % (x, y + 3, w, colour))
            out.append('<text x="%.1f" y="%d" fill="#f0f0f5" '
                       'font-size="11">%s</text>' % (x + 3, y + 18, name))
    st = req["stats"]
    out.append('<text x="30" y="220" fill="#b4f0c8" font-size="13">'
               'showreel %s: %d scenes, %d checkpoints, %s, '
               'captions %.0f%%'
               '</text>' % (req["title"], st["scenes"],
                            st["checkpoints"], st["aspect"],
                            100 * st["caption_coverage"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def showreel_chapters_text(title, source, scenes, capture, **kwargs):
    req = showreel_compile(title, source, scenes, capture, **kwargs)
    lines = ["# showreel chapters: %s" % req["title"]]
    for r in req["scenes"]:
        lines.append("%.3f %s frame %d seek %.3f %s"
                     % (r["start_s"], r["id"],
                        int(round(r["start_s"] * req["fps"])),
                        r["start_s"], r["copy"]))
    return "\n".join(lines) + "\n"


def showreel_manifest_text(title, source, scenes, capture, **kwargs):
    req = showreel_compile(title, source, scenes, capture, **kwargs)
    st = req["stats"]
    lines = ["showreel manifest: %s" % req["title"],
             "scenes: %d checkpoints: %d assets: %d"
             % (st["scenes"], st["checkpoints"], st["assets"]),
             "viewport: %sx%s scale: %s frames: %d seek: frame/fps"
             % (st["viewport"][0], st["viewport"][1],
                st["device_scale"], req["frames"]),
             "aspect: %s export: %s" % (st["aspect"],
                                        st["export_size"]),
             "sha256: %s" % req["sha256"]]
    if req["source"]:
        lines.append("source %s local-only deterministic %s"
                     % (req["source"]["id"],
                        str(req["source"]["sha256"])[:16]))
    for r in req["exports"]:
        lines.append("export %s %s %s" % (r["kind"], r["aspect"],
                                          r["sha256"][:16]))
    return "\n".join(lines) + "\n"


def showreel_export_json_text(title, source, scenes, capture,
                              **kwargs):
    import json as _json
    return _json.dumps(showreel_compile(title, source, scenes,
                                        capture, **kwargs),
                       indent=2, sort_keys=True) + "\n"


def showreel_export_csv_text(title, source, scenes, capture,
                             **kwargs):
    req = showreel_compile(title, source, scenes, capture, **kwargs)
    lines = ["scene,start_s,end_s,start_frame,seek_s"]
    for r in req["scenes"]:
        frame = int(round(r["start_s"] * req["fps"]))
        lines.append("%s,%.3f,%.3f,%d,%.3f"
                     % (r["id"], r["start_s"], r["end_s"], frame,
                        frame / req["fps"]))
    return "\n".join(lines) + "\n"


def _showreel_kwargs(d):
    return {"checkpoints": d.get("checkpoints"),
            "assets": d.get("assets"), "exports": d.get("exports"),
            "verification": d.get("verification"),
            "captions": d.get("captions"), "probes": d.get("probes"),
            "duration_s": d.get("duration_s"), "fps": d.get("fps", 24)}


def _showreel_raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("showreel-board-undeclared", "error",
            "showreel name not declared", "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("showreel-licence", "error",
            "licence %r is not contract-only "
            "(ConardLi/garden-skills, MIT verified via web search "
            "2026-12-12; deterministic code-rendered showreel "
            "contract; house pattern contract-only, "
            "host/browser/encoder outside, no code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = showreel_compile(d.get("title"), d.get("source"),
                                 d.get("scenes"), d.get("capture"),
                                 **_showreel_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("showreel-invalid-input", "error", str(exc),
            "declare a showreel the compiler can hold", "declared")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"scenes": st["scenes"],
                 "checkpoints": st["checkpoints"],
                 "checkpoint_kinds": st["checkpoint_kinds"],
                 "assets": st["assets"], "viewport": st["viewport"],
                 "device_scale": st["device_scale"],
                 "export_size": st["export_size"],
                 "captured_frames": st["captured_frames"],
                 "aspect": st["aspect"], "frames": proof["frames"],
                 "caption_coverage": st["caption_coverage"],
                 "ship_ready": st["ship_ready"]}
        checks = (
            ("showreel-bad-source", st["bad_source"], "source invalid: %s" % (st["bad_source"],), "declare a hashed local-only page/scene source", "source"),
            ("showreel-nondeterministic", st["nondeterministic"], "source not deterministic %s" % (st["nondeterministic"],), "deterministic true; uses_random/uses_wall_clock/remote_fetch false", "source"),
            ("showreel-bad-asset", st["bad_assets"] or st["duplicate_assets"], "bad/duplicate assets %s" % (st["bad_assets"] + st["duplicate_assets"],), "unique local hashed assets", "source"),
            ("showreel-remote-asset", st["remote_assets"], "remote assets %s" % (st["remote_assets"],), "local assets only; remote blocks", "source"),
            ("showreel-bad-scene", st["bad_scenes"] or st["duplicate_scenes"], "bad/duplicate scenes %s" % (st["bad_scenes"] + st["duplicate_scenes"],), "unique scenes with declared copy", "scenes"),
            ("showreel-unaligned", st["unaligned"], "scenes not frame-aligned at fps %s" % (st["unaligned"],), "align scene bounds to whole frames", "scenes"),
            ("showreel-tiling", st["tiling"], "scenes do not tile: %s" % (st["tiling"],), "tile the piece end to end without gaps", "scenes"),
            ("showreel-bad-duration", st["bad_duration"], "declared duration_s differs from the scenes", "match duration_s to the scenes", "scenes"),
            ("showreel-bad-checkpoint", st["bad_checkpoints"] or st["duplicate_checkpoints"], "bad/duplicate checkpoints %s" % (st["bad_checkpoints"] + st["duplicate_checkpoints"],), "unique checkpoints, kind script/theme/outline/storyboard/copy", "checkpoints"),
            ("showreel-missing-checkpoint", st["missing_checkpoints"], "missing checkpoints %s" % (st["missing_checkpoints"],), "declare script, theme and outline checkpoints", "checkpoints"),
            ("showreel-unapproved-checkpoint", st["unapproved_checkpoints"], "checkpoints not approved %s" % (st["unapproved_checkpoints"],), "approve every checkpoint before capture", "checkpoints"),
            ("showreel-late-checkpoint", st["late_checkpoints"], "checkpoints approved after capture %s" % (st["late_checkpoints"],), "approved_before_capture must be true", "checkpoints"),
            ("showreel-bad-capture", st["bad_capture"], "capture manifest invalid: viewport/scale/frame_count", "declare viewport, device scale and frame_count = duration x fps", "capture"),
            ("showreel-frame-gaps", st["frame_gaps"], "frame indices not contiguous 0..N-1 %s" % (st["frame_gaps"],), "capture every frame, ranges covering all", "capture"),
            ("showreel-bad-seek", st["bad_seek"], "seek times not frame/fps %s" % (st["bad_seek"],), "seek deterministically to frame/fps", "capture"),
            ("showreel-dropped-frames", st["dropped_frames"], "dropped frames %s" % (st["dropped_frames"],), "no dropped frames", "capture"),
            ("showreel-duplicated-frames", st["duplicated_frames"], "duplicated frames %s" % (st["duplicated_frames"],), "no duplicated frames", "capture"),
            ("showreel-bad-export", st["bad_exports"], "bad exports %s" % (st["bad_exports"],), "hashed mp4, aspect 9:16/16:9/1:1 sized to the ratio", "ship"),
            ("showreel-export-size", st["export_size_mismatch"], "export size != viewport x device scale %s" % (st["export_size_mismatch"],), "export at viewport times device scale", "capture"),
            ("showreel-missing-mp4", st["missing_mp4"], "no mp4 export", "export the rendered mp4", "ship"),
            ("showreel-unverified", st["bad_verification"], "verification not frames/hash matched", "verify frames and hash before shipping", "ship"),
            ("showreel-big-caption", st["big_chunks"], "caption chunks over 42 chars %s" % (st["big_chunks"],), "bound caption chunks", "captions"),
            ("showreel-caption-outside", st["caption_outside"], "captions outside their scene %s" % (st["caption_outside"],), "caption inside the named scene", "captions"),
            ("showreel-probe-unknown", st["probe_unknown"], "probes outside the piece %s" % (st["probe_unknown"],), "probe inside the piece", "ship"),
            ("showreel-probe-mismatch", st["probe_mismatches"], "probe mismatches %s" % (st["probe_mismatches"],), "fix the scenes or the probe", "ship"),
        )
        for code, bad, message, fix, stage in checks:
            if bad:
                add(code, "error", message, fix, stage)
        if st["caption_coverage"] < 0.5:
            add("showreel-caption-coverage", "error",
                "captions cover only %.0f%% of the piece"
                % (100 * st["caption_coverage"],),
                "caption at least half the piece", "captions")
        if st["unlabelled"]:
            add("showreel-unlabelled", "warning",
                "scenes without a label %s" % (st["unlabelled"],),
                "label every scene", "scenes")
        if st["fast_captions"]:
            add("showreel-fast-caption", "warning",
                "caption(s) over 4 words/s: %s" % (st["fast_captions"],),
                "slow captions to reading speed", "captions")
        if complete:
            if rendered != proof:
                add("showreel-rendered-mismatch", "error",
                    "rendered showreel compile differs from "
                    "showreel_compile output",
                    "ship showreel_compile(...) verbatim", "ship")
            else:
                verified = True
    status = d.get("status", "completed") if isinstance(d, dict) else "completed"
    if status not in SHOWREEL_STATUSES:
        add("showreel-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("showreel-output-failed", "error", "showreel marked failed",
            "recompile the showreel; do not ship", "declared")
    return findings, complete, verified, facts


def _showreel_apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "showreel", raw, accepted, errors_first=True)


def _showreel_evaluate(d):
    return _gate_evaluate(_showreel_raw_findings,
                          _showreel_apply_accepted, d)


def _showreel_normalise(d):
    return _gate_normalise(
        d, "showreel",
        ("board", "licence", "title", "source",
         "scenes", "capture"),
        _showreel_kwargs)


def showreel_plan(d):
    """تخطّط بوابة showreel. ``d`` هي {"board":
    {"name"}, "licence": "contract-only", "title",
    "source", "scenes", "capture", "checkpoints",
    "assets", "exports", "verification",
    "captions", "probes", "duration_s", "fps",
    "rendered": <showreel_compile output>,
    "status", "accepted": [...]}. الجاهزية تحتاج
    صفر أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("showreel",
                      _showreel_normalise,
                      _showreel_evaluate, d)


showreel_check = _gate_check_fn(
    "showreel", "a", _showreel_evaluate,
    "showreel_coverage",
    doc="تتحقق من قاموس :func:`showreel_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


showreel_report = _gate_report_fn(
    "showreel", showreel_check,
    doc="نتيجة البوابة + عدّات لكل كود لقطعة واحدة.")


showreel_text = _gate_text_fn("showreel",
    showreel_check,
    doc="ملخص سطر واحد + سطر لكل نتيجة.")


def showreel_coverage():
    """ضمانات showreel السبع، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تجمّع وتقيّم
    عقد الشوريل المُصيَّر بالكود المعلن بنفسها
    (مصدر محلي مبصوم حتمي بلا عشوائية/ساعة/
    بعيد، نقاط تحقق معتمدة قبل الالتقاط، بيان
    التقاط إطارات متجاورة ببحث frame/fps، أصول
    محلية، تحقق MP4)؛ المضيف ومتصفحه ومُرمِّزه
    (MIT كما دوّنها القلم، عقد فقط) يبقون
    خارجًا."""
    return _gate_coverage(SHOWREEL_GUARANTEES, [
        ('declared', 'covered', 'contract-only licence declared'),
        ('source', 'covered', 'hashed local deterministic source, local hashed assets'),
        ('scenes', 'covered', 'scenes tile frame-aligned with copy'),
        ('capture', 'covered', 'contiguous frames, seek frame/fps, viewport x scale'),
        ('checkpoints', 'covered', 'script/theme/outline approved before capture'),
        ('captions', 'covered', 'bounded captions inside their scene'),
        ('ship', 'covered', 'mp4 aspect verification, captions, probes, hashed state')])


def _handler(payload):
    """حكم film.showreel على حزمة معلنة.

    بحمولة فيها title وsource وscenes وcapture
    بلا rendered يُجمَّع العقد هنا أولًا (mode:
    "measure")؛ بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "showreel needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("source") is None \
                or bundle.get("scenes") is None \
                or bundle.get("capture") is None:
            raise ValueError(
                "showreel needs rendered, or "
                "title+source+scenes+capture")
        bundle["rendered"] = showreel_compile(
            bundle["title"], bundle["source"],
            bundle["scenes"], bundle["capture"],
            **_showreel_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = showreel_report(showreel_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة عقد الشوريل المُصيَّر بالكود "
        "حتميًا محليًا: مصدر صفحة/مشهد محلي فقط "
        "مبصوم وحتمي بلا عشوائية ولا ساعة حائط "
        "ولا جلب بعيد (المصدر نفسه يُصيِّر "
        "الإطارات نفسها) وأصول فريدة محلية "
        "مبصومة وأصل بعيد يحجب، ومشاهد تبلط "
        "القطعة محاذاة للإطارات بنص شاشة معلن، "
        "ونقاط تحقق script/theme/outline على "
        "الأقل كلها معتمدة ومعتمدة قبل الالتقاط، "
        "وبيان التقاط يثبت كل إطار بمؤشرات "
        "متجاورة 0..N-1 وبحث frame/fps ومنفذ "
        "عرض × مقياس جهاز يساوي مقاس التصدير "
        "وبلا إطار ساقط أو مكرر، وتعليقات داخل "
        "مشهدها تغطي نصف القطعة، وتصدير MP4 "
        "مبصوم بنسبة 9:16/16:9/1:1 وتحقق إطارات "
        "وبصمة، ومجسّات مشهد عند زمن تتحقق ضد "
        "المحسوب، وورقة PNG وأشرطة SVG وفصول "
        "وبيان وتصدير JSON وCSV قبل الشحن "
        "(showreel garden-skills deterministic "
        "code-rendered motion showreel local "
        "source no random wall clock remote "
        "checkpoints approved before capture frame "
        "manifest contiguous seek viewport device "
        "scale probes ship auditable)",
        "board{name}, licence, title, source, "
        "scenes, capture, checkpoints?, assets?, "
        "exports?, verification?, captions?, "
        "probes?, duration_s?, fps?, "
        "rendered? | title+source+scenes+capture, "
        "accepted?"),
}
