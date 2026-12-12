"""بوابة عقد قائمة قرارات تحرير JSON وسجل
اللقطات (film.edljson).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``edljson`` في القلم الحي: التحرير مستند
JSON صريح واحد بأنواع JSON فقط ومخطط/إصدار
معروفين وبصمة قانونية (sort_keys) تُعاد حسابها
وتطابق المعلنة، وسطحا المحرر الإنسان والوكيل
يشيران إلى بصمة المستند نفسها، وأصول فريدة
مبصومة بأنواع video/still/music ومدد موجبة،
وكل أصل فيديو مستعمل يحمل سجل لقطات (ما يعرضه،
وأفضل سطور مرتبة داخل الأصل، ولحظات قص داخل
الأصل، ونص مقروء على الشاشة؛ المستعمل بلا سجل
يحجب وغير المستعمل يحذّر)، وبحوث أبرز لحظات
محفوظة فريدة بعنوان وطلب ونتائج على أصول
مسجلة معروفة ولحظات داخل الأصل ودرجات 0..1
مرتبة تنازليًا والمختار منها يهبط داخل مدى
مصدر مقطع على الخط وإلا حجب، ومقاطع مسار
رئيسي تبلط القطعة من الطرف للطرف محاذاة
للإطارات على أصول فيديو/ثابتة معروفة بمدى
مصدر داخل الأصل ومدة تساوي الخارج ناقص
الداخل، وتراكبات نص داخل القطعة بأسلوب لون/
صندوق/حد معلن وz فريد حيث تتداخل، وموسيقى
داخل القطعة على أصول موسيقى بكسب محدود،
ونسبة عرض 16:9/9:16/1:1/4:5/4:3/custom
بمقاس يطابقها وصندوق قص مُطبَّع داخل الإطار
بنسبة محفوظة معلنة وصورة داخل صورة داخل
الإطار، وتعليقات مثبتة داخل القطعة بمؤلف ونص
وعلم حل، ومشاركة view/comment/edit ومشاركة
التحرير تثبّت بصمة المستند، وتصدير MP4 مبصوم
بدرجة draft/standard/high بمقاس النسبة وتحقق
إطاراته تساوي المدة × المعدل وبصمته تطابق،
وتعليقات محدودة القطع تغطي نصف القطعة على
الأقل، ومجسّات {t_s, expect_clip,
expect_overlay} تُتحقق ضد الحالة المحسوبة،
وحالة أي زمن حتمية ومُجزّأة. نموذج
clawnify/OpenVideo مدروس منها (MIT موثقة ببحث
ويب 2026-12-12، 13 نجمة، كما دوّنها القلم؛
عقد فقط، المضيف خارجًا) — لا محرر ولا مضيف
ولا وكيل ولا Drive ولا كود ولا نص مضمّن، ولا
يُدّعى أن المضيف أو وكيله شُغّلا.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل؛ بحث edljson وOpenVideo في white_rose
لم يجد شيئًا): ``film.coedit`` سجل أفعال
وعمليات مشترك، و``film.leasecut`` عقدة تحرير
بمقترحات ودليل، و``film.fcpbridge`` جسر
FCPXML بزمن كسري ودفتر، و``film.txedit``
تحرير نص مفرّغ وتصدير NLE، و``film.mockedit``
جلسة MCP تجريبية؛ لا شيء قبلها جمّع بصمة
مستند EDL بصيغة JSON صريحة مشتركة بين سطحي
إنسان ووكيل مع سجل لقطات لكل أصل وبحوث أبرز
محفوظة تشير للحظات مسجلة ونسبة/قص/صورة-في-
صورة وتعليقات/مشاركة وتصدير MP4 بدرجة جودة
في بوابة واحدة.

- :func:`edljson_compile` تجميع العقد.
- :func:`edljson_document_hash` بصمة المستند.
- :func:`edljson_at` حالة القطعة عند زمن.
- :func:`edljson_export_json_text` تصدير JSON.
- :func:`edljson_export_csv_text` تصدير CSV.
- :func:`edljson_png_bytes` ورقة مقاطع PNG.
- :func:`edljson_svg_text` أشرطة مقاطع SVG.
- :func:`edljson_chapters_text` فصول المقاطع.
- :func:`edljson_manifest_text` بيان البحوث.
- البوابة ``edljson_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, document, timeline, assets,
  footage_log, highlights, overlays, audio,
  format, comments, share, exports,
  verification, captions, probes, duration_s,
  fps, rendered, status, accepted} بسبع ضمانات.
  الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف clawnify/OpenVideo (MIT كما
دوّنها القلم، عقد فقط) ومحرره ووكيله وDrive
يبقون خارجًا؛ البوابة تجمّع وتقيّم وتحكم هنا
محليًا.
"""

import hashlib
import json
import math
import re

from .gate_report import gate_plan as _gate_plan
from .gate_report import gate_check as _gate_check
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

CAPABILITY = "film.edljson"

EDLJSON_GUARANTEES = (
    ("declared", "title and contract-only "
     "licence are declared; a claimed "
     "non-contract licence blocks"),
    ("document", "the edit is one plain-JSON "
     "document: only JSON types, known "
     "schema/version, canonical sort_keys "
     "sha256 recomputes and matches the "
     "declared document_sha256, and the human "
     "and agent editor surfaces both reference "
     "that same document hash"),
    ("footage", "assets are unique, hashed, "
     "kinded video/still/music with positive "
     "duration; every used video asset carries "
     "a footage log (shows text, best_lines "
     "sorted inside the asset, cutaway_moments "
     "inside the asset, readable_text list); an "
     "unlogged used asset blocks, an unlogged "
     "unused asset warns"),
    ("highlights", "saved highlights searches "
     "are unique with non-empty title+ask; "
     "results reference known logged assets, "
     "moments inside the asset, scores in 0..1 "
     "sorted descending; a selected result "
     "must land inside a timeline clip's "
     "source range or it blocks"),
    ("timeline", "main-track clips tile the "
     "piece end to end frame-aligned at fps, "
     "each referencing a known video/still "
     "asset with source in/out inside the "
     "asset and duration matching out-in; text "
     "overlays sit inside the piece with "
     "declared colour/box/outline style and "
     "unique z where they overlap; music items "
     "sit inside the piece referencing music "
     "assets with bounded gain"),
    ("presentation", "format aspect is "
     "16:9/9:16/1:1/4:5/4:3/custom with "
     "width/height matching the ratio; crop "
     "box normalized inside the frame with "
     "crop aspect matching a declared "
     "hold-aspect, PiP box inside the frame; "
     "comments anchored inside the piece with "
     "author+text and a resolved flag; share "
     "scope view/comment/edit, and an edit "
     "share must pin the document hash"),
    ("ship", "hashed mp4 export at a "
     "draft/standard/high quality tier sized "
     "to the format, verification frames equal "
     "duration times fps with matching hash; "
     "bounded captions cover at least half the "
     "piece; probes {t_s, expect_clip, "
     "expect_overlay} verify state, edljson_at "
     "deterministic and hashed, out-of-range "
     "refused; report, sheet, SVG, manifest and "
     "export JSON/CSV compiled "
     "deterministically and hashed"),
)
EDLJSON_STATUSES = ("completed", "failed")
EDLJSON_MAX_ITEMS = 65536
EDLJSON_SCHEMAS = ("edl-json", "openvideo-edl")
EDLJSON_VERSIONS = (1, "1", "1.0")
EDLJSON_ASSET_KINDS = ("video", "still", "music")
EDLJSON_ASPECTS = {"16:9": (16, 9), "9:16": (9, 16),
                   "1:1": (1, 1), "4:5": (4, 5),
                   "4:3": (4, 3)}
EDLJSON_QUALITIES = ("draft", "standard", "high")
EDLJSON_SHARE_SCOPES = ("view", "comment", "edit")
EDLJSON_SURFACES = ("human", "agent")

_SHA_RE = re.compile(r"[0-9a-f]{64}")


def _edljson_num(value, what):
    what = "edljson " + what
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)):
        raise ValueError("%s must be a number" % what)
    out = float(value)
    if out != out or out in (float("inf"),
                             float("-inf")):
        raise ValueError("%s must be finite" % what)
    return out


def _is_sha(value):
    return bool(_SHA_RE.fullmatch(str(value or "")))


def _json_bad(value, path="$"):
    """أول عقدة غير JSON صريحة كمسار، وإلا None."""
    if value is None or isinstance(value, (str, bool)):
        return None
    if isinstance(value, int):
        return None
    if isinstance(value, float):
        return None if math.isfinite(value) else path
    if isinstance(value, list):
        for i, item in enumerate(value):
            bad = _json_bad(item, "%s[%d]" % (path, i))
            if bad:
                return bad
        return None
    if isinstance(value, dict):
        for key, item in value.items():
            if not isinstance(key, str):
                return path
            bad = _json_bad(item, path + "." + key)
            if bad:
                return bad
        return None
    return path


def edljson_document_hash(payload):
    """بصمة sha256 قانونية لحمولة EDL بصيغة JSON
    صريحة (sort_keys)."""
    return hashlib.sha256(json.dumps(
        payload, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


def _digest(payload):
    return hashlib.sha256(json.dumps(
        payload, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


def _edljson_state(req, t_s):
    """حالة محسوبة عند ``t_s``: إطار ومقطع نشط
    وأصله وزمن مصدره وتراكبات وصوت وتعليق
    وبصمة المستند؛ مُجزّأة وحتمية."""
    clip = None
    for row in req["timeline"]:
        if row["start_s"] <= t_s < row["end_s"]:
            clip = row
            break
    overlays = [r["id"] for r in req["overlays"]
                if r["start_s"] <= t_s < r["end_s"]]
    audio = [r["id"] for r in req["audio"]
             if r["start_s"] <= t_s < r["end_s"]]
    caption = None
    for row in req["captions"]:
        if row["start_s"] <= t_s < row["end_s"]:
            caption = row["text"]
            break
    state = {"t_s": round(t_s, 6),
             "frame": int(t_s * req["fps"]),
             "clip": clip["id"] if clip else None,
             "asset": clip["asset"] if clip else None,
             "source_t_s":
                 round(clip["source_in_s"] + t_s
                       - clip["start_s"], 6)
                 if clip else None,
             "overlays": overlays, "audio": audio,
             "caption": caption,
             "document_sha256":
                 req["document"]["document_sha256"]}
    state["sha256"] = _digest(state)
    return state


def _check_lists(named):
    for name, value in named:
        if value is not None and not isinstance(
                value, list):
            raise ValueError(
                "edljson %s must be a list" % name)
        if isinstance(value, list) and len(
                value) > EDLJSON_MAX_ITEMS:
            raise ValueError(
                "edljson %s too large" % name)


def _payload(title, timeline, assets, footage_log,
             highlights, overlays, audio, format,
             comments, share):
    # تثبيت المشاركة يسمّي بصمة المستند، فهو
    # الحقل الوحيد المستبعد من الحمولة القانونية
    # التي يثبّتها
    return {"title": str(title).strip(),
            "assets": assets or [],
            "footage_log": footage_log or [],
            "highlights": highlights or [],
            "timeline": timeline or [],
            "overlays": overlays or [],
            "audio": audio or [],
            "format": format,
            "comments": comments or [],
            "share": {"scope": share.get("scope")}
            if isinstance(share, dict) else share}


def _parse_document(document, computed_hash,
                    non_json):
    bad = []
    if non_json:
        bad.append("non-json:" + non_json)
    if not isinstance(document, dict):
        bad.append("document")
        return None, bad
    if document.get("schema") not in EDLJSON_SCHEMAS:
        bad.append("schema")
    if document.get("version") not in EDLJSON_VERSIONS:
        bad.append("version")
    declared = document.get("document_sha256")
    if declared is not None \
            and declared != computed_hash:
        bad.append("document_sha256-mismatch")
    surfaces = document.get("surfaces")
    surface_rows = []
    if not isinstance(surfaces, list):
        bad.append("surfaces")
    else:
        kinds = [s.get("kind")
                 if isinstance(s, dict) else None
                 for s in surfaces]
        for kind in EDLJSON_SURFACES:
            if kinds.count(kind) != 1:
                bad.append("surface-" + kind)
        for surface in surfaces:
            if isinstance(surface, dict):
                if surface.get("document_sha256") \
                        != computed_hash:
                    bad.append(
                        "surface-hash-"
                        + str(surface.get("kind")))
                surface_rows.append(
                    {"kind": surface.get("kind"),
                     "document_sha256":
                         surface.get("document_sha256")})
    row = {"schema": document.get("schema"),
           "version": document.get("version"),
           "document_sha256": computed_hash,
           "declared_sha256": declared,
           "surfaces": surface_rows}
    return row, bad


def _parse_assets(assets):
    rows, bad, duplicate = {}, [], []
    for row in assets or []:
        try:
            span = _edljson_num(
                row.get("duration_s"),
                "asset duration_s") \
                if isinstance(row, dict) else None
        except Exception:
            span = None
        if not isinstance(row, dict) \
                or not str(row.get("id") or "").strip() \
                or row.get("kind") \
                not in EDLJSON_ASSET_KINDS \
                or not _is_sha(row.get("sha256")) \
                or span is None or span <= 0:
            bad.append(str(row.get("id"))
                       if isinstance(row, dict)
                       else repr(row))
            continue
        if row["id"] in rows:
            duplicate.append(row["id"])
            continue
        rows[row["id"]] = {"id": row["id"],
                           "kind": row["kind"],
                           "sha256": row["sha256"],
                           "duration_s": span}
    if not rows:
        bad.append("assets")
    return rows, bad, duplicate


def _parse_log(footage_log, asset_rows):
    rows, bad, duplicate = {}, [], []
    for row in footage_log or []:
        if not isinstance(row, dict) \
                or row.get("asset") not in asset_rows \
                or asset_rows[row["asset"]]["kind"] \
                != "video" \
                or not str(row.get("shows") or "").strip() \
                or not isinstance(
                    row.get("best_lines"), list) \
                or not isinstance(
                    row.get("cutaway_moments"), list) \
                or not isinstance(
                    row.get("readable_text"), list) \
                or not all(
                    isinstance(x, str)
                    for x in row.get("readable_text")
                    or []):
            bad.append(str(row.get("asset"))
                       if isinstance(row, dict)
                       else repr(row))
            continue
        if row["asset"] in rows:
            duplicate.append(row["asset"])
            continue
        span = asset_rows[row["asset"]]["duration_s"]
        lines, last_t = [], -1.0
        for line in row["best_lines"]:
            try:
                t_s = _edljson_num(
                    line.get("t_s"), "best_line t_s") \
                    if isinstance(line, dict) else None
            except Exception:
                t_s = None
            if t_s is None or not 0 <= t_s <= span \
                    or not str(line.get("text")
                               or "").strip() \
                    or t_s < last_t:
                bad.append(row["asset"] + ":best_lines")
                lines = None
                break
            last_t = t_s
            lines.append({"t_s": t_s,
                          "text": str(line["text"])})
        if lines is None:
            continue
        moments = []
        for moment in row["cutaway_moments"]:
            try:
                t_s = _edljson_num(moment,
                                   "cutaway moment")
            except Exception:
                t_s = None
            if t_s is None or not 0 <= t_s <= span:
                bad.append(
                    row["asset"] + ":cutaway_moments")
                moments = None
                break
            moments.append(t_s)
        if moments is None:
            continue
        rows[row["asset"]] = {
            "asset": row["asset"],
            "shows": str(row["shows"]).strip(),
            "best_lines": lines,
            "cutaway_moments": moments,
            "readable_text": list(row["readable_text"])}
    return rows, bad, duplicate


def _parse_clips(timeline, asset_rows, fps):
    rows, bad, duplicate, unlabelled = [], [], [], []
    unaligned, bad_range, seen = [], [], set()
    for row in timeline or []:
        try:
            start = _edljson_num(row.get("start_s"),
                                 "clip start_s")
            end = _edljson_num(row.get("end_s"),
                               "clip end_s")
            src_in = _edljson_num(
                row.get("source_in_s"),
                "clip source_in_s")
            src_out = _edljson_num(
                row.get("source_out_s"),
                "clip source_out_s")
        except Exception:
            bad.append(str(row.get("id"))
                       if isinstance(row, dict)
                       else repr(row))
            continue
        if not isinstance(row, dict) \
                or not str(row.get("id") or "").strip() \
                or row.get("asset") not in asset_rows \
                or asset_rows[row["asset"]]["kind"] \
                not in ("video", "still") \
                or end <= start or start < 0:
            bad.append(str(row.get("id"))
                       if isinstance(row, dict)
                       else repr(row))
            continue
        if row["id"] in seen:
            duplicate.append(row["id"])
            continue
        seen.add(row["id"])
        asset = asset_rows[row["asset"]]
        if src_in < 0 \
                or src_out > asset["duration_s"] \
                or src_out <= src_in \
                or abs((end - start)
                       - (src_out - src_in)) > 1e-6:
            bad_range.append(row["id"])
        if abs(start * fps - round(start * fps)) > 1e-6 \
                or abs(end * fps
                       - round(end * fps)) > 1e-6:
            unaligned.append(row["id"])
        if not str(row.get("label") or "").strip():
            unlabelled.append(row["id"])
        rows.append({"id": row["id"],
                     "asset": row["asset"],
                     "start_s": start, "end_s": end,
                     "source_in_s": src_in,
                     "source_out_s": src_out,
                     "label": str(row.get("label")
                                  or "")})
    rows.sort(key=lambda r: r["start_s"])
    return (rows, bad, duplicate, unlabelled,
            unaligned, bad_range)


def _tiling(rows, duration):
    gaps, cursor = [], 0.0
    for row in rows:
        if abs(row["start_s"] - cursor) > 1e-6:
            gaps.append(row["id"])
        cursor = row["end_s"]
    if rows and abs(cursor - duration) > 1e-6:
        gaps.append("end")
    return gaps


def _parse_highlights(highlights, asset_rows,
                      log_rows, clip_rows):
    rows, bad, duplicate = [], [], []
    unsorted, selected_unused, seen = [], [], set()
    for row in highlights or []:
        if not isinstance(row, dict) \
                or not str(row.get("id") or "").strip() \
                or not str(row.get("title")
                           or "").strip() \
                or not str(row.get("ask") or "").strip() \
                or not isinstance(
                    row.get("results"), list):
            bad.append(str(row.get("id"))
                       if isinstance(row, dict)
                       else repr(row))
            continue
        if row["id"] in seen:
            duplicate.append(row["id"])
            continue
        seen.add(row["id"])
        results, last_score = [], None
        for hit in row["results"]:
            try:
                moment = _edljson_num(
                    hit.get("t_s"), "highlight t_s")
                score = _edljson_num(
                    hit.get("score"), "highlight score")
            except Exception:
                bad.append(row["id"] + ":result")
                results = None
                break
            if not isinstance(hit, dict) \
                    or hit.get("asset") not in log_rows \
                    or not 0 <= moment <= asset_rows[
                        hit["asset"]]["duration_s"] \
                    or not 0 <= score <= 1:
                bad.append(row["id"] + ":result")
                results = None
                break
            if last_score is not None \
                    and score > last_score + 1e-9:
                unsorted.append(row["id"])
            last_score = score
            selected = hit.get("selected") is True
            landed = any(
                c["asset"] == hit["asset"]
                and c["source_in_s"] <= moment
                <= c["source_out_s"]
                for c in clip_rows)
            if selected and not landed:
                selected_unused.append(
                    row["id"] + ":" + hit["asset"])
            results.append({"asset": hit["asset"],
                            "t_s": moment,
                            "score": score,
                            "selected": selected,
                            "on_timeline": landed})
        if results is None:
            continue
        rows.append({"id": row["id"],
                     "title": str(row["title"]).strip(),
                     "ask": str(row["ask"]).strip(),
                     "results": results})
    return rows, bad, duplicate, unsorted, selected_unused


def _parse_overlays(overlays, duration):
    rows, bad, clash, seen = [], [], [], set()
    for row in overlays or []:
        try:
            start = _edljson_num(row.get("start_s"),
                                 "overlay start_s")
            end = _edljson_num(row.get("end_s"),
                               "overlay end_s")
        except Exception:
            bad.append(str(row.get("id"))
                       if isinstance(row, dict)
                       else repr(row))
            continue
        style = row.get("style") \
            if isinstance(row, dict) else None
        if not isinstance(row, dict) \
                or not str(row.get("id") or "").strip() \
                or not str(row.get("text")
                           or "").strip() \
                or end <= start or start < 0 \
                or end > duration \
                or not isinstance(row.get("z"), int) \
                or isinstance(row.get("z"), bool) \
                or not isinstance(style, dict) \
                or not str(style.get("colour")
                           or "").strip() \
                or not isinstance(style.get("box"), bool) \
                or not isinstance(
                    style.get("outline"), bool):
            bad.append(str(row.get("id"))
                       if isinstance(row, dict)
                       else repr(row))
            continue
        if row["id"] in seen:
            bad.append(row["id"])
            continue
        seen.add(row["id"])
        rows.append({"id": row["id"],
                     "text": str(row["text"]),
                     "start_s": start, "end_s": end,
                     "z": row["z"],
                     "style": {
                         "colour": str(style["colour"]),
                         "box": style["box"],
                         "outline": style["outline"]}})
    for i, a in enumerate(rows):
        for b in rows[i + 1:]:
            if a["z"] == b["z"] \
                    and a["start_s"] < b["end_s"] \
                    and b["start_s"] < a["end_s"]:
                clash.append(a["id"] + "/" + b["id"])
    return rows, bad, clash


def _parse_audio(audio, asset_rows, duration):
    rows, bad, seen = [], [], set()
    for row in audio or []:
        try:
            start = _edljson_num(row.get("start_s"),
                                 "audio start_s")
            end = _edljson_num(row.get("end_s"),
                               "audio end_s")
            gain = _edljson_num(row.get("gain"),
                                "audio gain")
            src_in = _edljson_num(
                row.get("source_in_s", 0),
                "audio source_in_s")
        except Exception:
            bad.append(str(row.get("id"))
                       if isinstance(row, dict)
                       else repr(row))
            continue
        if not isinstance(row, dict) \
                or not str(row.get("id") or "").strip() \
                or row.get("asset") not in asset_rows \
                or asset_rows[row["asset"]]["kind"] \
                != "music" \
                or end <= start or start < 0 \
                or end > duration \
                or not 0 <= gain <= 1 or src_in < 0 \
                or src_in + (end - start) \
                > asset_rows[row["asset"]][
                    "duration_s"] + 1e-6:
            bad.append(str(row.get("id"))
                       if isinstance(row, dict)
                       else repr(row))
            continue
        if row["id"] in seen:
            bad.append(row["id"])
            continue
        seen.add(row["id"])
        rows.append({"id": row["id"],
                     "asset": row["asset"],
                     "start_s": start, "end_s": end,
                     "gain": gain,
                     "source_in_s": src_in})
    return rows, bad


def _box(box, names):
    try:
        return [_edljson_num(box.get(name), name)
                for name in names]
    except Exception:
        return None


def _parse_format(format):
    bad = []
    if not isinstance(format, dict):
        return None, ["format"]
    aspect = format.get("aspect")
    width, height = format.get("width"), \
        format.get("height")
    if aspect != "custom" \
            and aspect not in EDLJSON_ASPECTS:
        bad.append("aspect")
    if not isinstance(width, int) \
            or isinstance(width, bool) \
            or not isinstance(height, int) \
            or isinstance(height, bool) \
            or width <= 0 or height <= 0:
        bad.append("size")
    elif aspect in EDLJSON_ASPECTS:
        aw, ah = EDLJSON_ASPECTS[aspect]
        if abs(width * ah - height * aw) \
                > max(aw, ah):
            bad.append("ratio")
    crop = format.get("crop")
    crop_row = None
    if crop is not None:
        values = _box(crop, ("x", "y", "w", "h")) \
            if isinstance(crop, dict) else None
        # أسماء الخطأ في القلم crop x/y/w/h؛ القيم
        # نفسها تُحسب هنا بلا اعتماد على الرسالة
        if values is None:
            cx = cy = cw = ch = None
        else:
            cx, cy, cw, ch = values
        if cx is None or cx < 0 or cy < 0 \
                or cw <= 0 or ch <= 0 \
                or cx + cw > 1 + 1e-9 \
                or cy + ch > 1 + 1e-9:
            bad.append("crop-outside")
        else:
            hold = crop.get("hold_aspect")
            if hold is not None:
                if hold not in EDLJSON_ASPECTS \
                        or not isinstance(width, int) \
                        or not isinstance(height, int) \
                        or height <= 0 \
                        or abs((cw * width)
                               / (ch * height)
                               - EDLJSON_ASPECTS[hold][0]
                               / EDLJSON_ASPECTS[hold][1]) \
                        > 0.02:
                    bad.append("crop-hold-aspect")
            crop_row = {"x": cx, "y": cy, "w": cw,
                        "h": ch, "hold_aspect": hold}
    pip = format.get("pip")
    pip_row = None
    if pip is not None:
        values = _box(pip, ("x", "y", "w", "h")) \
            if isinstance(pip, dict) else None
        if values is None:
            px = py = pw = ph = None
        else:
            px, py, pw, ph = values
        if px is None or px < 0 or py < 0 \
                or pw <= 0 or ph <= 0 \
                or px + pw > 1 + 1e-9 \
                or py + ph > 1 + 1e-9:
            bad.append("pip-outside")
        else:
            pip_row = {"x": px, "y": py, "w": pw,
                       "h": ph}
    row = {"aspect": aspect, "width": width,
           "height": height, "crop": crop_row,
           "pip": pip_row}
    return row, bad


def _parse_comments(comments, duration):
    rows, bad = [], []
    for row in comments or []:
        try:
            t_s = _edljson_num(row.get("t_s"),
                               "comment t_s")
        except Exception:
            bad.append(repr(row))
            continue
        if not isinstance(row, dict) \
                or not 0 <= t_s < duration \
                or not str(row.get("author")
                           or "").strip() \
                or not str(row.get("text")
                           or "").strip() \
                or not isinstance(
                    row.get("resolved"), bool):
            bad.append(str(row.get("author"))
                       if isinstance(row, dict)
                       else repr(row))
            continue
        rows.append({"t_s": t_s,
                     "author": str(row["author"]),
                     "text": str(row["text"]),
                     "resolved": row["resolved"]})
    return rows, bad


def _parse_share(share, computed_hash):
    bad, row = [], None
    if share is not None:
        if not isinstance(share, dict) \
                or share.get("scope") \
                not in EDLJSON_SHARE_SCOPES:
            bad.append("scope")
        else:
            if share["scope"] == "edit" \
                    and share.get("document_sha256") \
                    != computed_hash:
                bad.append("edit-share-unpinned")
            row = {"scope": share["scope"],
                   "document_sha256":
                       share.get("document_sha256")}
    return row, bad


def _parse_exports(exports, format_row):
    rows, bad = [], []
    for row in exports or []:
        if not isinstance(row, dict) \
                or row.get("kind") != "mp4" \
                or not _is_sha(row.get("sha256")) \
                or row.get("quality") \
                not in EDLJSON_QUALITIES \
                or (format_row is not None
                    and (row.get("width")
                         != format_row["width"]
                         or row.get("height")
                         != format_row["height"])):
            bad.append(str(row.get("kind"))
                       if isinstance(row, dict)
                       else repr(row))
            continue
        rows.append({"kind": "mp4",
                     "sha256": row["sha256"],
                     "quality": row["quality"],
                     "width": row.get("width"),
                     "height": row.get("height")})
    return rows, bad


def _parse_captions(captions, duration):
    rows, big, fast, outside = [], [], [], []
    covered = 0.0
    for row in captions or []:
        if not isinstance(row, dict):
            outside.append(repr(row))
            continue
        try:
            start = _edljson_num(row.get("start_s"),
                                 "caption start_s")
            end = _edljson_num(row.get("end_s"),
                               "caption end_s")
        except Exception:
            outside.append(str(row.get("text")))
            continue
        text = str(row.get("text") or "")
        if end <= start or start < 0 \
                or end > duration or not text.strip():
            outside.append(text[:24])
            continue
        if len(text) > 42:
            big.append(text[:24])
        if len(text.split()) / max(end - start, 1e-9) > 4:
            fast.append(text[:24])
        covered += end - start
        rows.append({"start_s": start, "end_s": end,
                     "text": text})
    coverage = min(covered / duration, 1.0) \
        if duration else 0.0
    return rows, big, fast, outside, coverage


def _parse_probes(probes, clip_rows, overlay_rows,
                  audio_rows, caption_rows, fps,
                  duration, document_row,
                  computed_hash):
    rows, unknown, mismatches = [], [], []
    for row in probes or []:
        if not isinstance(row, dict):
            unknown.append(repr(row))
            continue
        try:
            t_s = _edljson_num(row.get("t_s"),
                               "probe t_s")
        except Exception:
            unknown.append(str(row.get("t_s")))
            continue
        if t_s < 0 or t_s >= duration:
            unknown.append(str(t_s))
            continue
        state = _edljson_state(
            {"timeline": clip_rows,
             "overlays": overlay_rows,
             "audio": audio_rows,
             "captions": caption_rows, "fps": fps,
             "document": document_row
             or {"document_sha256": computed_hash}},
            t_s)
        passed = (row.get("expect_clip") is None
                  or row["expect_clip"] == state["clip"]) \
            and (row.get("expect_overlay") is None
                 or row["expect_overlay"]
                 in state["overlays"])
        if not passed:
            mismatches.append(
                [t_s, row.get("expect_clip"),
                 state["clip"],
                 row.get("expect_overlay"),
                 state["overlays"]])
        rows.append({"t_s": t_s,
                     "expect_clip": row.get("expect_clip"),
                     "expect_overlay":
                         row.get("expect_overlay"),
                     "clip": state["clip"],
                     "overlays": state["overlays"],
                     "passed": passed})
    return rows, unknown, mismatches


def edljson_compile(title, document, timeline,
                    assets=None, footage_log=None,
                    highlights=None, overlays=None,
                    audio=None, format=None,
                    comments=None, share=None,
                    exports=None, verification=None,
                    captions=None, probes=None,
                    duration_s=None, fps=24):
    """تجمّع عقد EDL بصيغة JSON صريحة: مستند
    واحد مبصوم مشترك بين سطحي إنسان ووكيل،
    وأصول مبصومة بسجل لقطات، وبحوث أبرز محفوظة،
    ومسار رئيسي مبلط بتراكبات وموسيقى،
    ونسبة/قص/صورة-في-صورة، وتعليقات/مشاركة،
    وتصدير MP4 بدرجة جودة وتحقق وتعليقات
    ومجسّات. ترجع مجاميع مقاسة وقوائم صفوف
    سيئة وبصمة محتوى. ترفع ValueError على
    أشكال مشوّهة؛ الانتهاكات الدلالية تهبط في
    ``stats``."""
    if not str(title or "").strip():
        raise ValueError("edljson title required")
    fps = _edljson_num(fps, "fps")
    if fps <= 0:
        raise ValueError(
            "edljson fps must be positive")
    _check_lists((("timeline", timeline),
                  ("assets", assets),
                  ("footage_log", footage_log),
                  ("highlights", highlights),
                  ("overlays", overlays),
                  ("audio", audio),
                  ("comments", comments),
                  ("exports", exports),
                  ("captions", captions),
                  ("probes", probes)))
    payload = _payload(title, timeline, assets,
                       footage_log, highlights,
                       overlays, audio, format,
                       comments, share)
    non_json = _json_bad(payload)
    computed_hash = None
    if not non_json:
        computed_hash = edljson_document_hash(payload)
    document_row, bad_document = _parse_document(
        document, computed_hash, non_json)
    asset_rows, bad_assets, duplicate_assets = \
        _parse_assets(assets)
    log_rows, bad_log, duplicate_log = _parse_log(
        footage_log, asset_rows)
    (clip_rows, bad_clips, duplicate_clips,
     unlabelled, unaligned,
     bad_source_range) = _parse_clips(
        timeline, asset_rows, fps)
    duration = max([r["end_s"] for r in clip_rows],
                   default=0.0)
    if duration <= 0:
        raise ValueError(
            "edljson duration_s must be positive")
    bad_duration = []
    if duration_s is not None and abs(
            _edljson_num(duration_s, "duration_s")
            - duration) > 1e-6:
        bad_duration.append("duration_s")
    tiling = _tiling(clip_rows, duration)
    used_assets = {r["asset"] for r in clip_rows}
    unlogged_used = sorted(
        a for a in used_assets
        if asset_rows[a]["kind"] == "video"
        and a not in log_rows)
    unlogged_unused = sorted(
        a for a, r in asset_rows.items()
        if r["kind"] == "video" and a not in log_rows
        and a not in used_assets)
    (highlight_rows, bad_highlights,
     duplicate_highlights, unsorted_results,
     selected_unused) = _parse_highlights(
        highlights, asset_rows, log_rows, clip_rows)
    overlay_rows, bad_overlays, overlay_z_clash = \
        _parse_overlays(overlays, duration)
    audio_rows, bad_audio = _parse_audio(
        audio, asset_rows, duration)
    format_row, bad_format = _parse_format(format)
    comment_rows, bad_comments = _parse_comments(
        comments, duration)
    share_row, bad_share = _parse_share(
        share, computed_hash)
    frames = int(round(duration * fps))
    export_rows, bad_exports = _parse_exports(
        exports, format_row)
    mp4 = export_rows[0] if export_rows else None
    bad_verification = []
    if not isinstance(verification, dict) \
            or not verification.get("verified") \
            or verification.get("frames") != frames \
            or mp4 is None \
            or verification.get("sha256") \
            != mp4["sha256"]:
        bad_verification.append("verification")
    (caption_rows, big_chunks, fast_captions,
     timeline_outside,
     coverage) = _parse_captions(captions, duration)
    (probe_rows, probe_unknown,
     probe_mismatches) = _parse_probes(
        probes, clip_rows, overlay_rows, audio_rows,
        caption_rows, fps, duration, document_row,
        computed_hash)
    stats = {
        "assets": len(asset_rows),
        "asset_kinds": sorted(
            {r["kind"] for r in asset_rows.values()}),
        "logged": len(log_rows),
        "best_lines": sum(len(r["best_lines"])
                          for r in log_rows.values()),
        "cutaways": sum(len(r["cutaway_moments"])
                        for r in log_rows.values()),
        "highlights": len(highlight_rows),
        "highlight_results": sum(
            len(r["results"]) for r in highlight_rows),
        "selected": sum(
            1 for r in highlight_rows
            for h in r["results"] if h["selected"]),
        "clips": len(clip_rows),
        "overlays": len(overlay_rows),
        "audio": len(audio_rows),
        "comments": len(comment_rows),
        "resolved_comments": sum(
            1 for r in comment_rows if r["resolved"]),
        "aspect": format_row["aspect"]
        if format_row else None,
        "quality": mp4["quality"] if mp4 else None,
        "document_sha256": computed_hash,
        "caption_coverage": coverage,
        "caption_chunks": len(caption_rows),
        "duration_s": duration,
        "bad_document": bad_document,
        "bad_assets": bad_assets,
        "duplicate_assets": duplicate_assets,
        "bad_log": bad_log,
        "duplicate_log": duplicate_log,
        "unlogged_used": unlogged_used,
        "unlogged_unused": unlogged_unused,
        "bad_highlights": bad_highlights,
        "duplicate_highlights": duplicate_highlights,
        "unsorted_results": unsorted_results,
        "selected_unused": selected_unused,
        "bad_clips": bad_clips,
        "duplicate_clips": duplicate_clips,
        "unaligned": unaligned,
        "bad_source_range": bad_source_range,
        "tiling": tiling,
        "bad_duration": bad_duration,
        "bad_overlays": bad_overlays,
        "overlay_z_clash": overlay_z_clash,
        "bad_audio": bad_audio,
        "bad_format": bad_format,
        "bad_comments": bad_comments,
        "bad_share": bad_share,
        "bad_exports": bad_exports,
        "missing_mp4": mp4 is None,
        "bad_verification": bad_verification,
        "big_chunks": big_chunks,
        "fast_captions": fast_captions,
        "timeline_outside": timeline_outside,
        "probe_unknown": probe_unknown,
        "probe_mismatches": probe_mismatches,
        "unlabelled": unlabelled}
    stats["ship_ready"] = not any((
        bad_document, bad_assets, duplicate_assets,
        bad_log, duplicate_log, unlogged_used,
        bad_highlights, duplicate_highlights,
        unsorted_results, selected_unused, bad_clips,
        duplicate_clips, unaligned, bad_source_range,
        tiling, bad_duration, bad_overlays,
        overlay_z_clash, bad_audio, bad_format,
        bad_comments, bad_share, bad_exports,
        stats["missing_mp4"], bad_verification,
        big_chunks, timeline_outside, probe_unknown,
        probe_mismatches, coverage < 0.5))
    req = {"title": str(title).strip(),
           "document": document_row,
           "assets": [asset_rows[k]
                      for k in sorted(asset_rows)],
           "footage_log": [log_rows[k]
                           for k in sorted(log_rows)],
           "highlights": highlight_rows,
           "timeline": clip_rows,
           "overlays": overlay_rows,
           "audio": audio_rows,
           "format": format_row,
           "comments": comment_rows,
           "share": share_row,
           "exports": export_rows,
           "verification": verification
           if isinstance(verification, dict) else None,
           "captions": caption_rows,
           "probes": probe_rows,
           "duration_s": duration, "fps": fps,
           "frames": frames, "stats": stats}
    req["sha256"] = _digest(req)
    return req


def edljson_at(title, document, timeline, t_s,
               **kwargs):
    """حالة عند ``t_s``؛ خارج المدى يُرفض."""
    req = edljson_compile(title, document, timeline,
                          **kwargs)
    t_s = _edljson_num(t_s, "t_s")
    if t_s < 0 or t_s >= req["duration_s"]:
        raise ValueError(
            "edljson t_s %r outside the piece"
            % (t_s,))
    return _edljson_state(req, t_s)


def edljson_png_bytes(title, document, timeline,
                      **kwargs):
    """ورقة مقاطع وتراكبات وصوت وتعليقات PNG."""
    import io as _io
    from PIL import Image, ImageDraw
    req = edljson_compile(title, document, timeline,
                          **kwargs)
    img = Image.new("RGB", (1100, 420), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 16), "edljson %s"
              % req["title"][:52],
              fill=(240, 240, 245))
    total = max(req["duration_s"], 1e-9)
    colours = [(53, 165, 140), (233, 196, 106),
               (120, 160, 230), (220, 120, 140)]
    rows = (("clips",
             [(r["start_s"], r["end_s"], r["id"])
              for r in req["timeline"]], 50),
            ("overlays",
             [(r["start_s"], r["end_s"], r["id"])
              for r in req["overlays"]], 100),
            ("audio",
             [(r["start_s"], r["end_s"], r["id"])
              for r in req["audio"]], 150),
            ("captions",
             [(r["start_s"], r["end_s"], r["text"])
              for r in req["captions"]], 200))
    for label, items, y in rows:
        draw.text((30, y + 5), label,
                  fill=(200, 210, 230))
        draw.rectangle([150, y, 760, y + 26],
                       fill=(52, 56, 72))
        for i, (start, end, name) in enumerate(items):
            x0 = 150 + 610 * start / total
            x1 = 150 + 610 * end / total
            draw.rectangle(
                [x0, y + 3, max(x1, x0 + 2), y + 23],
                fill=colours[i % len(colours)])
            if x1 - x0 > 45:
                draw.text((x0 + 3, y + 6),
                          str(name)[:12],
                          fill=(20, 20, 28))
    st = req["stats"]
    draw.text((30, 260),
              "assets %d logged %d highlights %d "
              "clips %d overlays %d"
              % (st["assets"], st["logged"],
                 st["highlights"], st["clips"],
                 st["overlays"]),
              fill=(180, 240, 200))
    draw.text((30, 290),
              "aspect %s quality %s frames %d "
              "captions %.0f%%"
              % (st["aspect"], st["quality"],
                 req["frames"],
                 100 * st["caption_coverage"]),
              fill=(180, 240, 200))
    draw.text((30, 380), "sha %s" % req["sha256"][:16],
              fill=(180, 240, 200))
    buffer = _io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def edljson_svg_text(title, document, timeline,
                     **kwargs):
    """أشرطة مقاطع وتعليقات SVG."""
    req = edljson_compile(title, document, timeline,
                          **kwargs)
    total = max(req["duration_s"], 1e-9)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="300">',
           '<rect width="1100" height="300" '
           'fill="#181820"/>']
    rows = (([(r["start_s"], r["end_s"], r["id"])
              for r in req["timeline"]], "#35a58c"),
            ([(r["start_s"], r["end_s"],
               r["text"][:12])
              for r in req["captions"]], "#e9c46a"))
    for i, (items, colour) in enumerate(rows):
        y = 40 + i * 50
        out.append(
            '<rect x="150" y="%d" width="610" '
            'height="30" fill="#343848"/>' % y)
        for start, end, name in items:
            x = 150 + 610 * start / total
            w = max(610 * (end - start) / total, 2)
            out.append(
                '<rect x="%.1f" y="%d" width="%.1f" '
                'height="24" fill="%s"/>'
                % (x, y + 3, w, colour))
            out.append(
                '<text x="%.1f" y="%d" fill="#f0f0f5" '
                'font-size="11">%s</text>'
                % (x + 3, y + 18, name))
    st = req["stats"]
    out.append(
        '<text x="30" y="220" fill="#b4f0c8" '
        'font-size="13">edljson %s: %d logged, '
        '%d highlights, %s, captions %.0f%%</text>'
        % (req["title"], st["logged"],
           st["highlights"], st["aspect"],
           100 * st["caption_coverage"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def edljson_chapters_text(title, document, timeline,
                          **kwargs):
    """فصول المقاطع بمدى مصدرها."""
    req = edljson_compile(title, document, timeline,
                          **kwargs)
    lines = ["# edljson chapters: %s" % req["title"]]
    for row in req["timeline"]:
        lines.append("%.3f %s %s %.3f-%.3f %s"
                     % (row["start_s"], row["id"],
                        row["asset"],
                        row["source_in_s"],
                        row["source_out_s"],
                        row["label"]))
    return "\n".join(lines) + "\n"


def edljson_manifest_text(title, document, timeline,
                          **kwargs):
    """بيان بحوث الأبرز والتصديرات."""
    req = edljson_compile(title, document, timeline,
                          **kwargs)
    st = req["stats"]
    lines = ["edljson manifest: %s" % req["title"],
             "assets: %d logged: %d highlights: %d "
             "clips: %d overlays: %d"
             % (st["assets"], st["logged"],
                st["highlights"], st["clips"],
                st["overlays"]),
             "aspect: %s quality: %s document: %s"
             % (st["aspect"], st["quality"],
                (st["document_sha256"] or "")[:16]),
             "sha256: %s" % req["sha256"]]
    for row in req["highlights"]:
        lines.append("highlight %s %s results %d"
                     % (row["id"], row["title"],
                        len(row["results"])))
    for row in req["exports"]:
        lines.append("export %s %s %s"
                     % (row["kind"], row["quality"],
                        row["sha256"][:16]))
    return "\n".join(lines) + "\n"


def edljson_export_json_text(title, document,
                             timeline, **kwargs):
    """تصدير التجميع JSON."""
    return json.dumps(
        edljson_compile(title, document, timeline,
                        **kwargs),
        indent=2, sort_keys=True) + "\n"


def edljson_export_csv_text(title, document,
                            timeline, **kwargs):
    """تصدير مقاطع الخط الرئيسي CSV."""
    req = edljson_compile(title, document, timeline,
                          **kwargs)
    lines = ["clip,asset,start_s,end_s,"
             "source_in_s,source_out_s"]
    for row in req["timeline"]:
        lines.append("%s,%s,%.3f,%.3f,%.3f,%.3f"
                     % (row["id"], row["asset"],
                        row["start_s"], row["end_s"],
                        row["source_in_s"],
                        row["source_out_s"]))
    return "\n".join(lines) + "\n"


def _edljson_kwargs(d):
    return {"assets": d.get("assets"),
            "footage_log": d.get("footage_log"),
            "highlights": d.get("highlights"),
            "overlays": d.get("overlays"),
            "audio": d.get("audio"),
            "format": d.get("format"),
            "comments": d.get("comments"),
            "share": d.get("share"),
            "exports": d.get("exports"),
            "verification": d.get("verification"),
            "captions": d.get("captions"),
            "probes": d.get("probes"),
            "duration_s": d.get("duration_s"),
            "fps": d.get("fps", 24)}


def _edljson_raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) \
        else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("edljson-board-undeclared", "error",
            "edljson name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "") \
        .strip().lower()
    if licence != "contract-only":
        add("edljson-licence", "error",
            "licence %r is not contract-only "
            "(clawnify/OpenVideo, MIT verified via "
            "web search 2026-12-12; plain-JSON EDL "
            "contract; house pattern contract-only, "
            "editor/host/agent/Drive outside, no "
            "code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = edljson_compile(
            d.get("title"), d.get("document"),
            d.get("timeline"), **_edljson_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("edljson-invalid-input", "error", str(exc),
            "declare a JSON EDL the compiler can "
            "hold", "declared")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"assets": st["assets"],
                 "logged": st["logged"],
                 "highlights": st["highlights"],
                 "selected": st["selected"],
                 "clips": st["clips"],
                 "overlays": st["overlays"],
                 "aspect": st["aspect"],
                 "quality": st["quality"],
                 "document_sha256":
                     st["document_sha256"],
                 "frames": proof["frames"],
                 "caption_coverage":
                     st["caption_coverage"],
                 "ship_ready": st["ship_ready"]}
        checks = [
            ("edljson-bad-document",
             st["bad_document"],
             "document invalid: %s"
             % (st["bad_document"],),
             "plain-JSON payload, known "
             "schema/version, document_sha256 "
             "recomputes, human+agent surfaces "
             "share the hash", "document"),
            ("edljson-bad-asset",
             st["bad_assets"]
             or st["duplicate_assets"],
             "bad/duplicate assets %s"
             % (st["bad_assets"]
                + st["duplicate_assets"],),
             "unique hashed assets, kind "
             "video/still/music, positive duration",
             "footage"),
            ("edljson-bad-log",
             st["bad_log"] or st["duplicate_log"],
             "bad/duplicate footage log %s"
             % (st["bad_log"]
                + st["duplicate_log"],),
             "shows, sorted best_lines and "
             "cutaways inside the asset, "
             "readable_text list", "footage"),
            ("edljson-unlogged-used",
             st["unlogged_used"],
             "used video assets without a footage "
             "log %s" % (st["unlogged_used"],),
             "log every used video asset before "
             "cutting", "footage"),
            ("edljson-bad-highlight",
             st["bad_highlights"]
             or st["duplicate_highlights"],
             "bad/duplicate highlights searches %s"
             % (st["bad_highlights"]
                + st["duplicate_highlights"],),
             "unique searches, title+ask, results "
             "on logged assets, moment inside, "
             "score 0..1", "highlights"),
            ("edljson-unsorted-results",
             st["unsorted_results"],
             "highlight results not sorted by "
             "score descending %s"
             % (st["unsorted_results"],),
             "sort results by score descending",
             "highlights"),
            ("edljson-selected-unused",
             st["selected_unused"],
             "selected highlight results not on "
             "the timeline %s"
             % (st["selected_unused"],),
             "cut every selected moment or "
             "deselect it", "highlights"),
            ("edljson-bad-clip",
             st["bad_clips"]
             or st["duplicate_clips"],
             "bad/duplicate clips %s"
             % (st["bad_clips"]
                + st["duplicate_clips"],),
             "unique clips on known video/still "
             "assets", "timeline"),
            ("edljson-unaligned", st["unaligned"],
             "clips not frame-aligned at fps %s"
             % (st["unaligned"],),
             "align clip bounds to whole frames",
             "timeline"),
            ("edljson-bad-source-range",
             st["bad_source_range"],
             "clip source range outside the asset "
             "or duration mismatch %s"
             % (st["bad_source_range"],),
             "source in/out inside the asset, "
             "duration equals out-in", "timeline"),
            ("edljson-tiling", st["tiling"],
             "main track does not tile: %s"
             % (st["tiling"],),
             "tile the piece end to end without "
             "gaps", "timeline"),
            ("edljson-bad-duration",
             st["bad_duration"],
             "declared duration_s differs from "
             "the timeline",
             "match duration_s to the clips",
             "timeline"),
            ("edljson-bad-overlay",
             st["bad_overlays"],
             "bad text overlays %s"
             % (st["bad_overlays"],),
             "overlays inside the piece with "
             "colour/box/outline style and integer "
             "z", "timeline"),
            ("edljson-overlay-z-clash",
             st["overlay_z_clash"],
             "overlapping overlays share a z %s"
             % (st["overlay_z_clash"],),
             "unique z where overlays overlap",
             "timeline"),
            ("edljson-bad-audio", st["bad_audio"],
             "bad music items %s"
             % (st["bad_audio"],),
             "music items inside the piece on "
             "music assets, gain 0..1", "timeline"),
            ("edljson-bad-format", st["bad_format"],
             "format invalid: %s"
             % (st["bad_format"],),
             "known aspect, size matching ratio, "
             "crop/PiP inside the frame, "
             "hold-aspect kept", "presentation"),
            ("edljson-bad-comment",
             st["bad_comments"],
             "bad comments %s"
             % (st["bad_comments"],),
             "comments anchored inside the piece, "
             "author+text, resolved flag",
             "presentation"),
            ("edljson-bad-share", st["bad_share"],
             "share invalid: %s" % (st["bad_share"],),
             "scope view/comment/edit; an edit "
             "share pins the document hash",
             "presentation"),
            ("edljson-bad-export", st["bad_exports"],
             "bad exports %s" % (st["bad_exports"],),
             "hashed mp4, quality "
             "draft/standard/high, size matches "
             "format", "ship"),
            ("edljson-missing-mp4",
             st["missing_mp4"], "no mp4 export",
             "export the rendered mp4", "ship"),
            ("edljson-unverified",
             st["bad_verification"],
             "verification not frames/hash matched",
             "verify frames and hash before "
             "shipping", "ship"),
            ("edljson-big-caption",
             st["big_chunks"],
             "caption chunks over 42 chars %s"
             % (st["big_chunks"],),
             "bound caption chunks", "ship"),
            ("edljson-caption-outside",
             st["timeline_outside"],
             "captions outside the piece %s"
             % (st["timeline_outside"],),
             "keep captions inside the piece",
             "ship"),
            ("edljson-probe-unknown",
             st["probe_unknown"],
             "probes outside the piece %s"
             % (st["probe_unknown"],),
             "probe inside the piece", "ship"),
            ("edljson-probe-mismatch",
             st["probe_mismatches"],
             "probe mismatches %s"
             % (st["probe_mismatches"],),
             "fix the timeline or the probe",
             "ship"),
        ]
        for code, bad, message, fix, stage in checks:
            if bad:
                add(code, "error", message, fix, stage)
        if st["caption_coverage"] < 0.5:
            add("edljson-caption-coverage", "error",
                "captions cover only %.0f%% of the "
                "piece"
                % (100 * st["caption_coverage"],),
                "caption at least half the piece",
                "ship")
        if st["unlogged_unused"]:
            add("edljson-unlogged-unused", "warning",
                "unused video assets without a "
                "footage log %s"
                % (st["unlogged_unused"],),
                "log or drop unused footage",
                "footage")
        if st["unlabelled"]:
            add("edljson-unlabelled", "warning",
                "clips without a label %s"
                % (st["unlabelled"],),
                "label every clip", "timeline")
        if st["fast_captions"]:
            add("edljson-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "ship")
        if complete:
            if rendered != proof:
                add("edljson-rendered-mismatch",
                    "error",
                    "rendered edljson compile "
                    "differs from edljson_compile "
                    "output",
                    "ship edljson_compile(...) "
                    "verbatim", "ship")
            else:
                verified = True
    status = d.get("status", "completed") \
        if isinstance(d, dict) else "completed"
    if status not in EDLJSON_STATUSES:
        add("edljson-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("edljson-output-failed", "error",
            "edljson marked failed",
            "recompile the JSON EDL; do not ship",
            "declared")
    return findings, complete, verified, facts


def _edljson_apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "edljson", raw, accepted, errors_first=True)


def _edljson_evaluate(d):
    return _gate_evaluate(_edljson_raw_findings,
                          _edljson_apply_accepted, d)


def _edljson_normalise(d):
    return _gate_normalise(
        d, "edljson",
        ("board", "licence", "title", "document",
         "timeline"),
        _edljson_kwargs)


def edljson_plan(d):
    """تخطّط بوابة edljson. ``d`` هي {"board":
    {"name"}, "licence": "contract-only", "title",
    "document", "timeline", "assets",
    "footage_log", "highlights", "overlays",
    "audio", "format", "comments", "share",
    "exports", "verification", "captions",
    "probes", "duration_s", "fps",
    "rendered": <edljson_compile output>,
    "status", "accepted": [...]}. الجاهزية تحتاج
    صفر أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("edljson",
                      _edljson_normalise,
                      _edljson_evaluate, d)


def edljson_check(plan):
    """تتحقق من قاموس :func:`edljson_plan`؛
    النتائج تُشتق من جديد ولا تُوثق."""
    return _gate_check("edljson", "a",
                       _edljson_evaluate,
                       edljson_coverage, plan)


edljson_report = _gate_report_fn(
    "edljson", edljson_check,
    doc="نتيجة البوابة + عدّات لكل كود لقطعة واحدة.")


edljson_text = _gate_text_fn("edljson",
    edljson_check,
    doc="ملخص سطر واحد + سطر لكل نتيجة.")


def edljson_coverage():
    """ضمانات edljson السبع، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تجمّع وتقيّم
    عقد EDL بصيغة JSON صريحة المعلن بنفسها
    (بصمة مستند مشتركة بين سطحي إنسان ووكيل،
    سجل لقطات، بحوث أبرز محفوظة، مسار رئيسي
    مبلط بتراكبات وموسيقى، نسبة/قص/صورة-في-
    صورة، تعليقات/مشاركة، تحقق MP4 بدرجة
    جودة، تعليقات)؛ محرر OpenVideo ومضيفه
    (MIT كما دوّنها القلم، عقد فقط) ووكيله
    وDrive يبقون خارجًا."""
    return _gate_coverage(
        EDLJSON_GUARANTEES,
        [("declared", "covered",
          "contract-only licence declared"),
         ("document", "covered",
          "plain-JSON document, canonical hash, "
          "human+agent surfaces"),
         ("footage", "covered",
          "hashed assets, footage log per used "
          "video"),
         ("highlights", "covered",
          "saved searches, scored results, "
          "selected on timeline"),
         ("timeline", "covered",
          "main track tiles, overlays styled, "
          "music bounded"),
         ("presentation", "covered",
          "aspect/crop/PiP, comments, pinned "
          "edit share"),
         ("ship", "covered",
          "mp4 quality tier verification, "
          "captions, probes, hashed state")])


def _handler(payload):
    """حكم film.edljson على حزمة معلنة.

    بحمولة فيها title وdocument وtimeline بلا
    rendered يُجمَّع العقد هنا أولًا (mode:
    "measure")؛ بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "edljson needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("document") is None \
                or bundle.get("timeline") is None:
            raise ValueError(
                "edljson needs rendered, or "
                "title+document+timeline")
        bundle["rendered"] = edljson_compile(
            bundle["title"], bundle["document"],
            bundle["timeline"],
            **_edljson_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = edljson_report(edljson_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة عقد قائمة قرارات تحرير JSON وسجل "
        "اللقطات: مستند JSON صريح واحد ببصمة "
        "قانونية مشتركة بين سطحي محرر إنسان "
        "ووكيل، وأصول مبصومة بسجل لقطات لكل "
        "فيديو مستعمل (ما يعرضه وأفضل سطور "
        "ولحظات قص ونص مقروء)، وبحوث أبرز "
        "لحظات محفوظة بدرجات مرتبة والمختار "
        "يهبط على الخط، ومسار رئيسي يبلط القطعة "
        "بمدى مصدر داخل الأصل وتراكبات نص "
        "بأسلوب وz فريد وموسيقى بكسب محدود، "
        "ونسبة عرض وقص وصورة-في-صورة وتعليقات "
        "ومشاركة تحرير مثبّتة البصمة، وتصدير "
        "MP4 بدرجة جودة وتحقق إطارات وبصمة، "
        "ومجسات مقطع وتراكب عند زمن تتحقق ضد "
        "المحسوب، وورقة PNG وأشرطة SVG وفصول "
        "وبيان وتصدير JSON وCSV قبل الشحن "
        "(edljson plain JSON EDL document hash "
        "human agent surfaces footage log "
        "highlights search overlays crop PiP "
        "comments share quality captions probes "
        "ship auditable OpenVideo)",
        "board{name}, licence, title, document, "
        "timeline, assets?, footage_log?, "
        "highlights?, overlays?, audio?, "
        "format?, comments?, share?, exports?, "
        "verification?, captions?, probes?, "
        "duration_s?, fps?, "
        "rendered? | title+document+timeline, "
        "accepted?"),
}
