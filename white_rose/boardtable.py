"""بوابة جدول الستوري بورد (film.boardtable).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``boardtable`` في القلم الحي (run158): جدول
لقطات معلن واحد — صفوف بمعرف ووسم وترتيب ووصف
وحوار ومدة أو نافذة بداية/نهاية وطريقة توليد
وحالة أصل وملاحظات وتعليق صوتي بمزاحة ومدة —
يُجمَّع إلى تبليط خط زمني بالترتيب (التداخل يحظر
والفجوة تحذّر)، ومعدل نطق الحوار بالكلمات/ثانية
(فوق 3 يحذّر وفوق 4.5 يحظر)، وجاهزية الأصول
(المفقود أو المسودة يحظر وطريقة none لا تحتاج
أصلًا)، وانسكاب التعليق الصوتي خارج لقطته يحظر،
وغطاءان حقيقيان عمودي 9:16 وأفقي 16:9 يشيران
للقطات معلنة، ومجموعة تصدير كاملة (markdown
وhtml وword وplain-text بأسماء بديلة مُطبَّعة)
وتغطية تعليقات مقاسة. نموذج
Yuuhann1999/agent-storyboard مدروس منها (MIT حسب
قائمة reporank، 406 نجوم كما دوّن القلم؛ عقد فقط،
المضيف خارجًا) — لا مضيف ولا كود ولا نص مضمّن،
ولا يُدّعى أن توليد أصول أو تركيب صوت أو كتابة
ملفات مضيف شُغّلوا.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل؛
بحث boardtable في white_rose لم يجد شيئًا):
``film.boardclock`` يجعل اللوحة المرسومة ساعة
الفيلم بقوالب ووسوم، و``film.narrsync`` يحاذي
السرد، و``film.revdeck`` يربط موافقات مراجعة
بالتمرير، و``film.stripboard`` يجدول شرائط
إنتاج؛ لا شيء قبلها جمّع جدول اللقطات نفسه —
وصف وحوار ومدة وطريقة وجاهزية أصل وتعليق صوتي
وغطاءان ومجموعة تصدير — في حزمة واحدة قابلة
للتدقيق.

- :func:`boardtable_compile` تجميع جدول اللقطات.
- :func:`boardtable_at` صف وأغطيته أو خلاصة.
- :func:`boardtable_export_json_text` تصدير JSON.
- :func:`boardtable_export_csv_text` تصدير CSV.
- :func:`boardtable_png_bytes` ورقة جدول PNG.
- :func:`boardtable_svg_text` كتل لقطات SVG.
- :func:`boardtable_chapters_text` سطور اللقطات.
- :func:`boardtable_manifest_text` بيان الجدول.
- البوابة ``boardtable_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, rows, covers, exports, duration_s,
  captions, rendered, status, accepted} بسبع
  ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف Yuuhann1999/agent-storyboard (MIT
حسب القائمة، عقد فقط) وتوليد الأصول وتركيب
الصوت وكتابة ملفات المضيف يبقون خارجًا؛ البوابة
تجمّع وتقيس وتحكم هنا محليًا.
"""

import csv
import hashlib
import io
import json
import math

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

CAPABILITY = "film.boardtable"

BOARDTABLE_GUARANTEES = (
    ("declared", "board named and licence "
     "contract-only (Yuuhann1999/agent-storyboard, "
     "MIT per reporank listing, 406 stars; house "
     "pattern contract-only, host outside, no code "
     "or text copied, and a claimed non-contract "
     "licence blocks)"),
    ("table", "the shot table is one declared "
     "table: rows with id, label, order, "
     "description, dialogue, duration or start/end "
     "window, generation method and notes; rows "
     "tile the timeline in order, overlaps block, "
     "gaps warn, duplicate ids or orders block"),
    ("dialogue", "dialogue fits its row: word "
     "count over row duration is the speaking "
     "rate; over 3 words/s warns and over 4.5 "
     "words/s blocks, so no line is written "
     "faster than it can be spoken"),
    ("assets", "every row that needs an asset "
     "ships only with an approved one: method "
     "generate, upload, draw or stock with a "
     "missing or draft asset blocks, method none "
     "needs no asset"),
    ("voiceover", "voiceover stays inside its "
     "shot: declared offset plus duration must "
     "fit the row window, a spill past the row "
     "end or a negative offset blocks, dialogue "
     "without voiceover and voiceover without "
     "dialogue warn"),
    ("covers", "both covers exist and are true: "
     "a vertical cover at 9:16 and a horizontal "
     "cover at 16:9 within tolerance, each "
     "referencing a declared shot; a wrong aspect "
     "or a missing orientation blocks"),
    ("exports", "the export set is complete "
     "(markdown, html, word and plain-text "
     "declared, aliases normalised), timeline "
     "bounds and caption coverage and reading "
     "speed are measured, captions under half "
     "block; sheet, SVG, chapters, manifest and "
     "export JSON/CSV are compiled "
     "deterministically and hashed"),
)
BOARDTABLE_STATUSES = ("completed", "failed")
BOARDTABLE_MAX_ITEMS = 65536
BOARDTABLE_METHODS = ("generate", "upload", "draw",
                      "stock", "none")
BOARDTABLE_ASSET_STATUSES = ("missing", "draft",
                             "approved", "none")
BOARDTABLE_ORIENTATIONS = ("vertical", "horizontal")
BOARDTABLE_COVER_ASPECTS = {"vertical": 9.0 / 16.0,
                            "horizontal": 16.0 / 9.0}
BOARDTABLE_ASPECT_TOL = 0.02
BOARDTABLE_EXPORT_FORMATS = ("markdown", "html",
                             "word", "plain-text")
BOARDTABLE_EXPORT_ALIASES = {
    "md": "markdown", "markdown": "markdown",
    "html": "html", "htm": "html",
    "word": "word", "docx": "word", "doc": "word",
    "plain-text": "plain-text", "text": "plain-text",
    "txt": "plain-text", "plain": "plain-text"}
BOARDTABLE_DIALOGUE_WARN_WPS = 3.0
BOARDTABLE_DIALOGUE_BLOCK_WPS = 4.5


def _num(value, what):
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)):
        raise ValueError(
            "%s must be a finite number" % what)
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(
            "%s must be a finite number" % what)
    return number


def _text(value):
    return str(value or "").strip()


def _union_seconds(spans, duration):
    covered, cur = 0.0, None
    for start, end in sorted(spans):
        start = max(0.0, start)
        end = min(duration, end)
        if end <= start:
            continue
        if cur is None or start > cur[1]:
            if cur is not None:
                covered += cur[1] - cur[0]
            cur = [start, end]
        else:
            cur[1] = max(cur[1], end)
    if cur is not None:
        covered += cur[1] - cur[0]
    return covered


def _duplicates(values):
    seen = {}
    for value in values:
        if value:
            seen[value] = seen.get(value, 0) + 1
    return sorted(k for k, v in seen.items() if v > 1)


def _mix(rows_, key):
    out = {}
    for row in rows_:
        if row[key]:
            out[row[key]] = out.get(row[key], 0) + 1
    return dict(sorted(out.items()))


def boardtable_compile(title, rows, covers, exports,
                       duration_s, captions=None):
    """Compile a declared storyboard shot table.

    Structural problems raise; contract
    violations are measured. Overlaps, unspoken-
    fast dialogue, missing or draft assets,
    voiceover spills, wrong or missing covers
    and an incomplete export set block; gaps,
    fast dialogue and unlabelled rows warn."""
    if not isinstance(title, str) or not title.strip():
        raise ValueError("boardtable title required")
    duration = _num(duration_s, "duration_s")
    if duration <= 0:
        raise ValueError("duration_s must be positive")
    for name, value in (("rows", rows),
                        ("covers", covers),
                        ("exports", exports),
                        ("captions", captions)):
        if value is not None and (
                not isinstance(value, (list, tuple))
                or len(value) > BOARDTABLE_MAX_ITEMS):
            raise ValueError("%s must be a list" % name)

    row_rows, bad_rows = [], []
    for item in rows or []:
        if not isinstance(item, dict):
            raise ValueError("row must be a dict")
        rid = _text(item.get("id"))
        method = _text(item.get("method")).lower()
        asset = _text(item.get("asset_status")
                      or item.get("asset")).lower()
        if not asset:
            asset = "none" if method == "none" \
                else "missing"

        def _opt(key, what):
            raw = item.get(key)
            return _num(raw, what) \
                if raw is not None else None

        start = _opt("start_s", "row start_s")
        end = _opt("end_s", "row end_s")
        row_dur = _opt("duration_s", "row duration_s")
        vo_offset = vo_dur = None
        voice = item.get("voiceover")
        if isinstance(voice, dict):
            if voice.get("offset_s") is not None:
                vo_offset = _num(voice.get("offset_s"),
                                 "voiceover offset_s")
            if voice.get("duration_s") is not None:
                vo_dur = _num(voice.get("duration_s"),
                              "voiceover duration_s")
        flat_off = _opt("voiceover_offset_s",
                        "voiceover offset_s")
        if flat_off is not None:
            vo_offset = flat_off
        flat_dur = _opt("voiceover_duration_s",
                        "voiceover duration_s")
        if flat_dur is not None:
            vo_dur = flat_dur
        bad = bool(not rid
                   or method not in BOARDTABLE_METHODS
                   or asset
                   not in BOARDTABLE_ASSET_STATUSES
                   or (start is None and end is None
                       and row_dur is None)
                   or (row_dur is not None
                       and row_dur <= 0)
                   or (start is not None
                       and end is not None
                       and end <= start)
                   or (vo_dur is not None
                       and vo_dur <= 0))
        if bad:
            bad_rows.append(rid or "?")
        row_rows.append({
            "id": rid, "label": _text(item.get("label")),
            "order": _num(item.get("order"),
                          "row order"),
            "description": _text(
                item.get("description")),
            "dialogue": _text(item.get("dialogue")),
            "notes": _text(item.get("notes")),
            "method": method, "asset_status": asset,
            "start_s": start, "end_s": end,
            "duration_s": row_dur,
            "voiceover_offset_s": vo_offset,
            "voiceover_duration_s": vo_dur})
    ordered = sorted(row_rows,
                     key=lambda r: (r["order"], r["id"]))
    cursor = 0.0
    for row in ordered:
        if row["start_s"] is None:
            row["start_s"] = cursor
        if row["end_s"] is None:
            row["end_s"] = row["start_s"] + (
                row["duration_s"] or 0.0)
        window = row["end_s"] - row["start_s"]
        if row["duration_s"] is not None and abs(
                row["duration_s"] - window) > 1e-6:
            bad_rows.append(row["id"] or "?")
        row["duration_s"] = round(window, 6)
        row["start_s"] = round(row["start_s"], 6)
        row["end_s"] = round(row["end_s"], 6)
        cursor = row["end_s"]
        words = len(row["dialogue"].split())
        row["dialogue_words"] = words
        row["speaking_wps"] = round(
            words / window, 6) if window > 0 else None
        for key in ("voiceover_offset_s",
                    "voiceover_duration_s"):
            if row[key] is not None:
                row[key] = round(row[key], 6)
    row_by_id = {}
    for row in row_rows:
        if row["id"] and row["id"] not in row_by_id:
            row_by_id[row["id"]] = row

    gaps, overlaps = [], []
    for prev, cur in zip(ordered, ordered[1:]):
        if cur["start_s"] > prev["end_s"] + 1e-9:
            gaps.append("%s>%s %.3fs"
                        % (prev["id"], cur["id"],
                           cur["start_s"]
                           - prev["end_s"]))
        if cur["start_s"] < prev["end_s"] - 1e-9:
            overlaps.append("%s>%s" % (prev["id"],
                                       cur["id"]))
    dialogue_fast, dialogue_too_fast = [], []
    asset_missing, asset_draft = [], []
    asset_unused, no_description = [], []
    vo_spill, vo_without_dialogue = [], []
    dialogue_without_vo = []
    for row in ordered:
        wps = row["speaking_wps"]
        if wps is not None and wps > \
                BOARDTABLE_DIALOGUE_BLOCK_WPS:
            dialogue_too_fast.append(
                "%s:%.2fwps" % (row["id"], wps))
        elif wps is not None and wps > \
                BOARDTABLE_DIALOGUE_WARN_WPS:
            dialogue_fast.append(
                "%s:%.2fwps" % (row["id"], wps))
        if row["method"] != "none":
            if row["asset_status"] in ("missing",
                                       "none"):
                asset_missing.append(row["id"])
            elif row["asset_status"] == "draft":
                asset_draft.append(row["id"])
        elif row["asset_status"] == "approved":
            asset_unused.append(row["id"])
        if not row["description"]:
            no_description.append(row["id"])
        if row["voiceover_duration_s"] is not None:
            offset = row["voiceover_offset_s"] or 0.0
            if offset < 0 or offset + \
                    row["voiceover_duration_s"] > \
                    row["duration_s"] + 1e-9:
                vo_spill.append(
                    "%s:%.3f+%.3f of %.3fs"
                    % (row["id"], offset,
                       row["voiceover_duration_s"],
                       row["duration_s"]))
            if not row["dialogue"]:
                vo_without_dialogue.append(row["id"])
        elif row["dialogue"]:
            dialogue_without_vo.append(row["id"])

    cover_rows, bad_covers = [], []
    unknown_shots, cover_aspect_bad = [], []
    for item in covers or []:
        if not isinstance(item, dict):
            raise ValueError("cover must be a dict")
        cid = _text(item.get("id"))
        orientation = _text(
            item.get("orientation")).lower()
        width = _num(item.get("width"), "cover width") \
            if item.get("width") is not None else None
        height = _num(item.get("height"),
                      "cover height") \
            if item.get("height") is not None else None
        if width is None and item.get("w") is not None:
            width = _num(item.get("w"), "cover w")
        if height is None and item.get("h") is not None:
            height = _num(item.get("h"), "cover h")
        shot = _text(item.get("shot"))
        bad = bool(not cid or orientation
                   not in BOARDTABLE_ORIENTATIONS
                   or not width or not height
                   or width <= 0 or height <= 0
                   or not shot)
        if shot and shot not in row_by_id:
            unknown_shots.append(shot)
        aspect = round(width / height, 6) \
            if width and height else None
        target = BOARDTABLE_COVER_ASPECTS.get(
            orientation)
        aspect_ok = bool(aspect and target and abs(
            aspect - target) / target
            <= BOARDTABLE_ASPECT_TOL)
        if not bad and not aspect_ok:
            cover_aspect_bad.append(
                "%s:%s %.3f vs %.3f"
                % (cid, orientation, aspect, target))
        if bad:
            bad_covers.append(cid or "?")
        cover_rows.append({
            "id": cid, "label": _text(item.get("label")),
            "orientation": orientation,
            "width": width, "height": height,
            "aspect": aspect, "aspect_ok": aspect_ok,
            "shot": shot})
    orientations_present = sorted({
        c["orientation"] for c in cover_rows
        if c["orientation"] in BOARDTABLE_ORIENTATIONS})
    covers_missing = [o for o in BOARDTABLE_ORIENTATIONS
                      if o not in orientations_present]

    export_rows, export_unknown = [], []
    for item in exports or []:
        raw = _text(item.get("format")
                    if isinstance(item, dict)
                    else item).lower()
        normalised = BOARDTABLE_EXPORT_ALIASES.get(raw)
        if normalised is None:
            export_unknown.append(raw or "?")
        elif normalised not in export_rows:
            export_rows.append(normalised)
    exports_missing = [f for f
                       in BOARDTABLE_EXPORT_FORMATS
                       if f not in export_rows]

    caption_rows, cspans, fast_captions = [], [], []
    timeline_outside = []
    for item in captions or []:
        if not isinstance(item, dict):
            raise ValueError("caption must be a dict")
        start = _num(item.get("start_s"),
                     "caption start_s")
        end = _num(item.get("end_s"), "caption end_s")
        if end <= start:
            raise ValueError("caption needs start < end")
        text = _text(item.get("text"))
        if start < 0 or end > duration + 1e-9:
            timeline_outside.append(text[:24] or "?")
        wps = len(text.split()) / (end - start)
        caption_rows.append({
            "start_s": round(start, 6),
            "end_s": round(end, 6), "text": text,
            "words_per_s": round(wps, 6)})
        cspans.append((start, end))
        if wps > 4.0:
            fast_captions.append(text[:24])
    for row in row_rows:
        if row["start_s"] < 0 or row["end_s"] \
                > duration + 1e-9:
            timeline_outside.append(row["id"] or "?")

    labels_by_text = {}
    for row in row_rows:
        if row["label"]:
            labels_by_text.setdefault(
                row["label"].lower(), []).append(
                    row["id"])
    timeline_coverage = round(_union_seconds(
        [(r["start_s"], r["end_s"])
         for r in row_rows], duration) / duration, 6)
    approved = [r["id"] for r in row_rows
                if r["asset_status"] == "approved"]
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "rows": row_rows,
        "covers": cover_rows,
        "exports": export_rows,
        "captions": caption_rows,
        "stats": {
            "rows": len(row_rows),
            "covers": len(cover_rows),
            "exports": len(export_rows),
            "method_mix": _mix(row_rows, "method"),
            "asset_mix": _mix(row_rows,
                              "asset_status"),
            "approved_assets": len(approved),
            "dialogue_words": sum(
                r["dialogue_words"] for r in row_rows),
            "gaps": gaps,
            "overlaps": overlaps,
            "dialogue_fast": dialogue_fast,
            "dialogue_too_fast": dialogue_too_fast,
            "asset_missing": asset_missing,
            "asset_draft": asset_draft,
            "asset_unused": asset_unused,
            "no_description": no_description,
            "voiceover_spill": vo_spill,
            "voiceover_without_dialogue":
                vo_without_dialogue,
            "dialogue_without_voiceover":
                dialogue_without_vo,
            "cover_aspect_bad": cover_aspect_bad,
            "covers_missing": covers_missing,
            "orientations_present":
                orientations_present,
            "exports_missing": exports_missing,
            "export_unknown": sorted(
                set(export_unknown)),
            "timeline_coverage": timeline_coverage,
            "ship_ready": bool(
                row_rows and not overlaps
                and not dialogue_too_fast
                and not asset_missing
                and not asset_draft
                and not vo_spill
                and not cover_aspect_bad
                and not covers_missing
                and not exports_missing
                and not unknown_shots
                and not bad_rows and not bad_covers
                and not timeline_outside),
            "unknown_shots": sorted(set(unknown_shots)),
            "bad_rows": sorted(set(bad_rows)),
            "bad_covers": sorted(set(bad_covers)),
            "duplicate_rows": _duplicates(
                [r["id"] for r in row_rows]),
            "duplicate_orders": _duplicates(
                [str(r["order"]) for r in row_rows]),
            "duplicate_covers": _duplicates(
                [c["id"] for c in cover_rows]),
            "timeline_outside": sorted(
                set(timeline_outside)),
            "unlabelled": (
                [r["id"] for r in row_rows
                 if not r["label"]]
                + [c["id"] for c in cover_rows
                   if not c["label"]]),
            "duplicate_label_text": {
                k: v for k, v in sorted(
                    labels_by_text.items())
                if len(v) > 1},
            "caption_coverage": round(
                _union_seconds(cspans, duration)
                / duration, 6),
            "fast_captions": fast_captions,
            "no_rows": not row_rows,
            "no_covers": not cover_rows,
            "no_exports": not export_rows}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def boardtable_at(title, rows, covers, exports,
                  duration_s, row_id, **kwargs):
    """Row + its covers (or the table summary);
    unknown row refused."""
    req = boardtable_compile(
        title, rows, covers, exports, duration_s,
        **kwargs)
    wanted = _text(row_id)
    if wanted.lower() == "summary":
        st = req["stats"]
        return {"summary": {
            "rows": st["rows"],
            "covers": st["covers"],
            "exports": st["exports"],
            "approved_assets": st["approved_assets"],
            "asset_missing": st["asset_missing"],
            "asset_draft": st["asset_draft"],
            "voiceover_spill": st["voiceover_spill"],
            "covers_missing": st["covers_missing"],
            "exports_missing": st["exports_missing"],
            "ship_ready": st["ship_ready"]},
            "row_count": st["rows"],
            "cover_count": st["covers"]}
    for row in req["rows"]:
        if row["id"] == wanted:
            return {"row": dict(row),
                    "covers": [
                        dict(c) for c in req["covers"]
                        if c["shot"] == wanted],
                    "exports": list(req["exports"])}
    raise ValueError("unknown row %r" % (row_id,))


def boardtable_export_json_text(
        title, rows, covers, exports, duration_s,
        **kwargs):
    """Shot-table export as JSON text, one row per
    shot plus covers and the export set."""
    req = boardtable_compile(
        title, rows, covers, exports, duration_s,
        **kwargs)
    st = req["stats"]
    payload = {"title": req["title"],
               "duration_s": req["duration_s"],
               "rows": st["rows"],
               "covers": st["covers"],
               "exports": req["exports"],
               "approved_assets":
                   st["approved_assets"],
               "asset_missing": len(
                   st["asset_missing"]),
               "asset_draft": len(st["asset_draft"]),
               "voiceover_spill": len(
                   st["voiceover_spill"]),
               "covers_missing": st["covers_missing"],
               "exports_missing":
                   st["exports_missing"],
               "ship_ready": st["ship_ready"],
               "sha256": req["sha256"],
               "row_rows": req["rows"],
               "cover_rows": req["covers"]}
    return json.dumps(payload, indent=2,
                      ensure_ascii=False) + "\n"


def boardtable_export_csv_text(
        title, rows, covers, exports, duration_s,
        **kwargs):
    """One row per shot as CSV, plus a totals
    row."""
    payload = json.loads(boardtable_export_json_text(
        title, rows, covers, exports, duration_s,
        **kwargs))
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(["shot", "order", "start_s",
                     "duration_s", "method",
                     "asset_status",
                     "dialogue_words",
                     "speaking_wps"])
    for row in payload["row_rows"]:
        writer.writerow(
            [row["id"], row["order"], row["start_s"],
             row["duration_s"], row["method"],
             row["asset_status"],
             row["dialogue_words"],
             row["speaking_wps"]])
    writer.writerow(
        ["total", payload["rows"], payload["covers"],
         len(payload["exports"]),
         payload["approved_assets"],
         payload["asset_missing"],
         payload["voiceover_spill"],
         payload["ship_ready"]])
    return buffer.getvalue()


def _ordered_rows(req):
    return sorted(req["rows"], key=lambda r: r["order"])


def boardtable_chapters_text(
        title, rows, covers, exports, duration_s,
        **kwargs):
    """Shot lines in table order with method and
    asset status, plus a totals line."""
    req = boardtable_compile(
        title, rows, covers, exports, duration_s,
        **kwargs)
    out_rows = [
        "shot %.3f %s %s %s %.1fs %s"
        % (row["start_s"], row["id"], row["method"],
           row["asset_status"], row["duration_s"],
           row["label"])
        for row in _ordered_rows(req)]
    st = req["stats"]
    out_rows.append(
        "shots %d covers %d exports %d approved %d "
        "missing %d spill %d captions %.0f%%"
        % (st["rows"], st["covers"], st["exports"],
           st["approved_assets"],
           len(st["asset_missing"]),
           len(st["voiceover_spill"]),
           100 * st["caption_coverage"]))
    return "\n".join(out_rows) + "\n"


def boardtable_manifest_text(
        title, rows, covers, exports, duration_s,
        **kwargs):
    """Shot-table manifest with every row's
    method, asset, dialogue rate and voiceover,
    plus covers and the export set."""
    req = boardtable_compile(
        title, rows, covers, exports, duration_s,
        **kwargs)
    st = req["stats"]
    out_rows = ["# boardtable %s %.3fs %d shots "
                "%d covers exports %s ship %s "
                "captions %.0f%% sha %s"
                % (req["title"], req["duration_s"],
                   st["rows"], st["covers"],
                   ",".join(req["exports"]),
                   st["ship_ready"],
                   100 * st["caption_coverage"],
                   req["sha256"][:16])]
    for row in _ordered_rows(req):
        out_rows.append(
            "shot %s order %s %.3f-%.3f %s %s "
            "words %d wps %s voiceover %s+%s %s"
            % (row["id"], row["order"],
               row["start_s"], row["end_s"],
               row["method"], row["asset_status"],
               row["dialogue_words"],
               row["speaking_wps"],
               row["voiceover_offset_s"],
               row["voiceover_duration_s"],
               row["label"]))
    for cover in req["covers"]:
        out_rows.append(
            "cover %s %s %sx%s aspect %s ok %s "
            "shot %s %s"
            % (cover["id"], cover["orientation"],
               cover["width"], cover["height"],
               cover["aspect"], cover["aspect_ok"],
               cover["shot"], cover["label"]))
    out_rows.append(
        "missing %s draft %s spill %s "
        "covers-missing %s exports-missing %s"
        % (st["asset_missing"] or "none",
           st["asset_draft"] or "none",
           st["voiceover_spill"] or "none",
           st["covers_missing"] or "none",
           st["exports_missing"] or "none"))
    return "\n".join(out_rows) + "\n"


def boardtable_png_bytes(
        title, rows, covers, exports, duration_s,
        **kwargs):
    """Shot-table sheet: one block per row sized
    by duration, coloured by asset readiness,
    with cover frames beside it."""
    from PIL import Image, ImageDraw
    req = boardtable_compile(
        title, rows, covers, exports, duration_s,
        **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 560), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "boardtable %s: %d shots %d covers "
              "approved %d ship %s"
              % (req["title"], st["rows"],
                 st["covers"], st["approved_assets"],
                 st["ship_ready"]),
              fill=(240, 240, 245))
    palette = {"approved": (53, 165, 140),
               "draft": (233, 196, 106),
               "missing": (220, 90, 90),
               "none": (120, 130, 160)}
    ordered = _ordered_rows(req)[:8]
    total = max(req["duration_s"], 1.0)
    x = 30.0
    for row in ordered:
        width = max(46.0, 640.0 * row["duration_s"]
                    / total)
        fill = palette.get(row["asset_status"],
                           (160, 160, 175))
        draw.rectangle([x, 90, x + width - 8, 250],
                       fill=fill)
        draw.text((x + 6, 104), row["id"][:12],
                  fill=(24, 24, 32))
        draw.text((x + 6, 128), row["method"][:10],
                  fill=(24, 24, 32))
        draw.text((x + 6, 152),
                  row["asset_status"][:10],
                  fill=(24, 24, 32))
        draw.text((x + 6, 176),
                  "%.1fs %dw" % (row["duration_s"],
                                 row["dialogue_words"]),
                  fill=(24, 24, 32))
        if row["voiceover_duration_s"] is not None:
            vo_w = (width - 20) * min(
                1.0, row["voiceover_duration_s"]
                / max(row["duration_s"], 0.001))
            draw.rectangle(
                [x + 6, 214, x + 6 + vo_w, 230],
                fill=(24, 24, 32))
        x += width
    for index, cover in enumerate(req["covers"][:2]):
        cx = 730 + index * 180
        if cover["orientation"] == "vertical":
            box = [cx, 90, cx + 90, 250]
        else:
            box = [cx, 130, cx + 160, 220]
        draw.rectangle(box, outline=(233, 196, 106),
                       width=3)
        draw.text((cx, 262),
                  "%s %s" % (cover["id"][:12],
                             cover["orientation"]),
                  fill=(240, 240, 245))
        draw.text((cx, 282),
                  "shot %s" % cover["shot"][:12],
                  fill=(180, 180, 195))
    y = 330
    for row in ordered:
        draw.text((30, y),
                  "%s %s %s %.1fs wps %s %s"
                  % (row["id"][:18], row["method"],
                     row["asset_status"],
                     row["duration_s"],
                     row["speaking_wps"],
                     row["label"][:28]),
                  fill=(220, 220, 232))
        y += 22
    notes = [
        "exports %s missing %s draft %s spill %d "
        "captions %.0f%%"
        % (",".join(req["exports"]),
           st["exports_missing"] or "none",
           st["asset_draft"] or "none",
           len(st["voiceover_spill"]),
           100 * st["caption_coverage"]),
        "boardtable sha %s" % req["sha256"][:16]]
    y = 516
    for note in notes:
        draw.text((30, y), note[:96],
                  fill=(180, 240, 200))
        y += 18
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def boardtable_svg_text(
        title, rows, covers, exports, duration_s,
        **kwargs):
    """Shot blocks sized by duration as SVG."""
    req = boardtable_compile(
        title, rows, covers, exports, duration_s,
        **kwargs)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="320">',
           '<rect width="1100" height="320" '
           'fill="#181820"/>']
    ordered = _ordered_rows(req)[:7]
    fills = {"approved": "#35a58c",
             "draft": "#e9c46a",
             "missing": "#dc5a5a",
             "none": "#7882a0"}
    total = max(req["duration_s"], 1.0)
    x = 50.0
    for row in ordered:
        width = max(60.0, 980.0 * row["duration_s"]
                    / total)
        out.append(
            '<rect id="shot-%s" x="%.0f" y="80" '
            'width="%.0f" height="140" fill="%s"/>'
            % (row["id"], x, width - 12,
               fills.get(row["asset_status"],
                         "#5a5a69")))
        out.append(
            '<text x="%.0f" y="244" fill="#f0f0f5" '
            'font-size="12">%s %s</text>'
            % (x + 4, row["id"], row["method"]))
        out.append(
            '<text x="%.0f" y="262" fill="#a0a0af" '
            'font-size="11">%s %.1fs</text>'
            % (x + 4, row["asset_status"],
               row["duration_s"]))
        x += width
    out.append(
        '<text x="30" y="292" fill="#b4f0c8" '
        'font-size="13">boardtable %s: %d shots, '
        '%d covers, exports %s</text>'
        % (req["title"], req["stats"]["rows"],
           req["stats"]["covers"],
           ",".join(req["exports"])))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _compile_kwargs(d):
    return {"captions": d.get("captions")}


# (stat key, code, severity, message template,
#  hint, guarantee) — message % stat value, or
# % (a, b, ...) when the key is a tuple of keys.
_FINDING_RULES = (
    (("duplicate_rows", "duplicate_orders",
      "duplicate_covers"),
     "boardtable-duplicate-id", "error",
     "duplicate row/order/cover %s %s %s",
     "one id and order per row and cover", "table"),
    (("bad_rows", "bad_covers"),
     "boardtable-bad-input", "error",
     "bad row/cover %s %s",
     "methods, asset statuses, windows "
     "and cover sizes inside their ranges", "table"),
    ("unknown_shots", "boardtable-unknown-ref",
     "error", "cover(s) reference unknown shot(s) %s",
     "reference declared shots only", "covers"),
    ("overlaps", "boardtable-overlap", "error",
     "shot rows overlap: %s",
     "tile the rows in order without overlap",
     "table"),
    ("dialogue_too_fast",
     "boardtable-dialogue-too-fast", "error",
     "dialogue faster than 4.5 words/s: %s",
     "lengthen the row or cut the line", "dialogue"),
    ("asset_missing", "boardtable-asset-missing",
     "error", "row(s) without an asset: %s",
     "generate, upload, draw or stock the "
     "asset before shipping", "assets"),
    ("asset_draft", "boardtable-asset-draft",
     "error", "row(s) with only a draft asset: %s",
     "approve the asset before shipping", "assets"),
    ("voiceover_spill", "boardtable-voiceover-spill",
     "error", "voiceover spills past its shot: %s",
     "fit offset plus duration inside "
     "the row window", "voiceover"),
    ("cover_aspect_bad", "boardtable-cover-aspect",
     "error", "cover aspect wrong: %s",
     "vertical 9:16, horizontal 16:9", "covers"),
    ("exports_missing", "boardtable-export-missing",
     "error", "export format(s) not declared: %s",
     "declare markdown, html, word and "
     "plain-text exports", "exports"),
    ("unlabelled", "boardtable-unlabelled",
     "warning", "unlabelled row/cover(s) %s",
     "label every row and cover", "table"),
    ("gaps", "boardtable-timeline-gap", "warning",
     "shot gaps %s",
     "tile the rows or declare the gap", "table"),
    ("dialogue_fast", "boardtable-dialogue-fast",
     "warning", "dialogue over 3 words/s: %s",
     "give the line breathing room", "dialogue"),
    ("no_description", "boardtable-no-description",
     "warning", "row(s) without a description %s",
     "describe what the shot shows", "table"),
    ("dialogue_without_voiceover",
     "boardtable-no-voiceover", "warning",
     "dialogue without voiceover %s",
     "align a voiceover to the line, or "
     "declare it silent", "voiceover"),
    ("voiceover_without_dialogue",
     "boardtable-voiceover-no-dialogue", "warning",
     "voiceover without dialogue %s",
     "write the line the voice speaks", "voiceover"),
    ("asset_unused", "boardtable-asset-unused",
     "warning",
     "approved asset on a method-none row %s",
     "use the asset or drop it", "assets"),
    ("export_unknown", "boardtable-export-unknown",
     "warning", "unknown export format(s) %s",
     "declare known export formats", "exports"),
    ("duplicate_label_text",
     "boardtable-duplicate-label", "warning",
     "label(s) shared: %s",
     "one label per shot", "table"),
    ("fast_captions", "boardtable-fast-caption",
     "warning", "caption(s) over 4 words/s: %s",
     "slow captions to reading speed", "exports"),
)


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) \
        else None
    if not isinstance(board, dict) \
            or not _text(board.get("name")):
        add("boardtable-board-undeclared", "error",
            "storyboard name not declared",
            "declare board {name}")
    licence = _text(d.get("licence")).lower() \
        if isinstance(d, dict) else ""
    if licence != "contract-only":
        add("boardtable-licence", "error",
            "licence %r is not contract-only "
            "(Yuuhann1999/agent-storyboard, MIT per "
            "reporank listing, 406 stars; house "
            "pattern contract-only, host outside, "
            "no code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = boardtable_compile(
            d.get("title"), d.get("rows"),
            d.get("covers"), d.get("exports"),
            d.get("duration_s"), **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("boardtable-invalid-input", "error",
            str(exc),
            "declare rows/covers/exports the "
            "compiler can hold",
            "table")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"rows": st["rows"],
                 "covers": st["covers"],
                 "exports": st["exports"],
                 "approved_assets":
                     st["approved_assets"],
                 "ship_ready": st["ship_ready"],
                 "sha256": proof["sha256"]}
        if st["no_rows"] or st["no_covers"] \
                or st["no_exports"]:
            add("boardtable-empty", "error",
                "no rows, covers or exports declared",
                "declare the shot table, both covers "
                "and the export set",
                "table")
        # Error rules first in declared order, with
        # the two computed messages (covers_missing,
        # timeline_outside, caption coverage) slotted
        # where the gate has always emitted them:
        # after cover-aspect / before warnings.
        for rule in _FINDING_RULES[:9]:
            _emit_rule(add, st, rule)
        if st["covers_missing"]:
            add("boardtable-cover-missing", "error",
                "no %s cover declared"
                % (", ".join(st["covers_missing"]),),
                "declare both a vertical and a "
                "horizontal cover",
                "covers")
        _emit_rule(add, st, _FINDING_RULES[9])
        if st["timeline_outside"]:
            add("boardtable-timeline-outside",
                "error",
                "row/caption outside the %.3fs "
                "piece: %s"
                % (proof["duration_s"],
                   st["timeline_outside"][:8]),
                "keep the rows inside the duration",
                "exports")
        if st["caption_coverage"] < 0.5:
            add("boardtable-caption-coverage",
                "error",
                "captions cover only %.0f%% of the "
                "timeline"
                % (100 * st["caption_coverage"],),
                "caption at least half the timeline",
                "exports")
        for rule in _FINDING_RULES[10:]:
            _emit_rule(add, st, rule)
        if complete:
            if rendered != proof:
                add("boardtable-rendered-mismatch",
                    "error",
                    "rendered boardtable compile "
                    "differs from boardtable_compile "
                    "output",
                    "ship boardtable_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in BOARDTABLE_STATUSES:
        add("boardtable-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("boardtable-output-failed", "error",
            "boardtable marked failed",
            "recompile the shot table; do not ship",
            "declared")
    return findings, complete, verified, facts


def _emit_rule(add, st, rule):
    keys, code, severity, template, hint, guarantee \
        = rule
    if isinstance(keys, tuple):
        values = tuple(st[k] for k in keys)
        if any(values):
            add(code, severity, template % values,
                hint, guarantee)
    elif st[keys]:
        add(code, severity, template % (st[keys],),
            hint, guarantee)


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        'boardtable', raw, accepted,
        errors_first=True)


def _evaluate(d):
    return _gate_evaluate(_raw_findings,
                          _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, 'boardtable',
        ('board', 'licence', 'title', 'rows',
         'covers', 'exports', 'duration_s'),
        _compile_kwargs)


def boardtable_plan(d):
    """Plan the boardtable gate. ``d`` is
    {"board": {"name"}, "licence":
    "contract-only", "title", "rows", "covers",
    "exports", "duration_s", "captions",
    "rendered": <boardtable_compile output>,
    "status", "accepted": [...]}. Ready needs
    zero errors AND completeness AND
    verification."""
    return _gate_plan("boardtable",
                      _normalise, _evaluate, d)


def boardtable_check(plan):
    """Validate a :func:`boardtable_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("boardtable", "a",
                       _evaluate,
                       boardtable_coverage, plan)


def boardtable_report(plan):
    """Gate result + per-code counts for one piece."""
    return _gate_report(boardtable_check,
                        boardtable_text, plan)


def boardtable_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("boardtable",
                      boardtable_check, plan)


def boardtable_coverage():
    """The seven boardtable guarantees, all
    enforced, plus honest pipeline coverage: the
    gate compiles the declared shot table itself
    (row tiling, dialogue speaking rate, asset
    readiness, voiceover alignment, cover aspect,
    export completeness, caption coverage); the
    agent-storyboard host (MIT per listing,
    contract only), asset generation, voice
    synthesis and host file write stay outside."""
    return _gate_coverage(
        BOARDTABLE_GUARANTEES,
        [('declared', 'covered',
          'storyboard, contract-only licence'),
         ('table', 'covered',
          'rows tile in order, overlaps block'),
         ('dialogue', 'covered',
          'speaking rate measured per row'),
         ('assets', 'covered',
          'approved asset required to ship'),
         ('voiceover', 'covered',
          'offset plus duration fits the shot'),
         ('covers', 'covered',
          'vertical 9:16 and horizontal 16:9'),
         ('exports', 'covered',
          'format set, captions, renders')])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title,
    rows, covers, exports, duration_s} فيُجمَّع
    هنا (mode: "measure")؛ بلا مخرج تُحكم الحزمة
    كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "boardtable needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("rows") is None \
                or bundle.get("covers") is None \
                or bundle.get("exports") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "boardtable needs rendered, or "
                "title+rows+covers+exports+"
                "duration_s")
        bundle["rendered"] = boardtable_compile(
            bundle["title"], bundle["rows"],
            bundle["covers"], bundle["exports"],
            bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = boardtable_report(boardtable_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة جدول الستوري بورد: صفوف لقطات معلنة "
        "بوصف وحوار ومدة وطريقة توليد وحالة أصل "
        "وملاحظات تُبلّط الخط الزمني بالترتيب "
        "والتداخل يحظر ومعدل نطق الحوار فوق 4.5 "
        "كلمة/ثانية يحظر والأصل المفقود أو "
        "المسودة يحظر وانسكاب التعليق الصوتي "
        "خارج لقطته يحظر وغطاءان عمودي 9:16 "
        "وأفقي 16:9 ومجموعة تصدير كاملة، وورقة "
        "جدول PNG ومخطط SVG وفصول وبيان وتصدير "
        "JSON وCSV قبل الشحن "
        "(boardtable storyboard shot table rows "
        "dialogue speaking rate asset readiness "
        "voiceover alignment covers export set "
        "auditable)",
        "board{name}, licence, title, rows, "
        "covers, exports, duration_s, captions?, "
        "rendered? | title+rows+covers+exports+"
        "duration_s, accepted?"),
}
