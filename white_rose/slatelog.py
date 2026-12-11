"""بوابة سجل الكلاكيت واللقطات (film.slatelog).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``slatelog`` في القلم الحي (run152): سطور
سيناريو معلنة (حوار/حركة، مشهد، أثمان صفحة) تُخطَّط
عليها إعدادات كاميرا (master/coverage) بمديات سطور
وسطور خارج الكادر، ولقطات لكل إعداد بتقييمات موقع
(circle/keep/hold/ng) وأرقام وكود زمني ومدة وصور
استمرارية، وتقارير كاميرا لكل لقطة (كاميرا، رول،
بعد بؤري، فتحة، ISO، حرارة لون، LUT، ترشيح، حركة)
تُجمَّع إلى تغطية لكل سطر وخلطات تقييم ولقطات
صالحة وتصدير ALE سطرًا لكل تقرير كاميرا JSON وCSV
ومصالحة إغلاق (wrap). نموذج SlateX (إشراف سيناريو
رقمي) مدروس منها (رخصة UNVERIFIED، قيادة سجلية فقط
كما دوّن القلم؛ نمط البيت يبقي المضيف خارجًا) —
عقد فقط، لا مضيف ولا كود مضمّن، ولا يُدّعى أن ملف
مضيف كُتب ولا أن سيناريو استُورد.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل؛
بحث slate/lined script/take log لم يجد إلا ألوان
مواد في ملفات Blender): ``film.scriptbreak`` تفكيك
سيناريو قبل التصوير، و``film.stripboard`` لوحة
شرائط وDOOD، و``film.shootcal`` تقويم أيام،
و``film.gitboard`` لوحة Git، و``film.retake``
إعادة لقطات؛ لا شيء قبلها جمّع سيناريو مخططًا
بمديات تغطية وخارج كادر وتقييمات لقطات وتقارير
كاميرا ومصالحة wrap في سجل واحد مع تعليقات.

- :func:`slatelog_compile` تجميع سجل اللقطات.
- :func:`slatelog_at` صف إعداد أو ملخص wrap.
- :func:`slatelog_takes_json_text` سجل JSON/ALE.
- :func:`slatelog_takes_csv_text` سجل CSV/ALE.
- :func:`slatelog_png_bytes` ورقة إعدادات PNG.
- :func:`slatelog_svg_text` كتل إعدادات SVG.
- :func:`slatelog_chapters_text` فصول الإعدادات.
- :func:`slatelog_manifest_text` بيان المصالحة.
- البوابة ``slatelog_plan/check/report/text/
  coverage`` تحكم على الحزمة {log, licence, title,
  lines, setups, takes, cameras, duration_s,
  captions, rendered, status, accepted} بسبع
  ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف SlateX (رخصة UNVERIFIED، قيادة
سجلية فقط، عقد فقط بنمط البيت) واستيراد السيناريو
وكتابة ملفات المضيف يبقون خارجًا؛ البوابة تجمّع
وتقيس وتحكم هنا محليًا.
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

CAPABILITY = "film.slatelog"

SLATELOG_GUARANTEES = (
    ("declared", "take log named and licence "
     "contract-only (SlateX digital script "
     "supervision, licence UNVERIFIED, record-only "
     "lead; the house pattern keeps the host "
     "outside, no code copied, and a claimed "
     "non-contract licence blocks)"),
    ("lines", "every script line declares an id, "
     "label, scene, kind dialogue or action and "
     "page-eighths; bad lines are measured, and "
     "the dialogue/action mix and total eighths "
     "are compiled"),
    ("coverage", "setup coverage spans anchored "
     "to script lines (master or coverage track, "
     "off-camera lines inside the span) compile "
     "into per-line coverage; a dialogue line "
     "with no coverage blocks, because an unlined "
     "dialogue line is a line nobody shot"),
    ("takes", "takes per setup with on-set ratings "
     "circle, keep, hold or ng, take numbers, "
     "timecode, duration and continuity stills "
     "compile into rating mixes and usable takes; "
     "a shot setup with no usable take blocks"),
    ("cameras", "per-take camera reports (camera, "
     "roll, focal length, aperture, ISO, colour "
     "temperature, LUT, filtration, movement) "
     "compile into an ALE-style one-row-per-camera "
     "export; a circled take with no camera "
     "report blocks"),
    ("wrap", "wrap reconciliation is compiled "
     "before wrap: unknown lines, setups and "
     "takes, duplicate take numbers, duplicate "
     "camera reports and missing fields are "
     "measured, never guessed"),
    ("captioned", "caption coverage and reading "
     "speed are measured; captions under half "
     "block; sheet, SVG, chapters, manifest and "
     "take-log JSON/CSV are compiled "
     "deterministically and hashed"),
)
SLATELOG_STATUSES = ("completed", "failed")
SLATELOG_MAX_ITEMS = 65536
SLATELOG_LINE_KINDS = ("dialogue", "action")
SLATELOG_TRACKS = ("master", "coverage")
SLATELOG_RATINGS = ("circle", "keep", "hold", "ng")
SLATELOG_USABLE = ("circle", "keep")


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


def _text(item, *keys):
    for key in keys:
        if key in item:
            return str(item.get(key) or "").strip()
    return ""


def _id_list(value):
    if value is None:
        return []
    if isinstance(value, str):
        return [value.strip()] if value.strip() else []
    if isinstance(value, (list, tuple)):
        return [str(v).strip() for v in value
                if str(v).strip()]
    return [str(value).strip()]


def _first_by_id(rows):
    out = {}
    for row in rows:
        if row["id"] and row["id"] not in out:
            out[row["id"]] = row
    return out


def _duplicates(values):
    seen = {}
    for value in values:
        if value:
            seen[value] = seen.get(value, 0) + 1
    return sorted(k for k, v in seen.items() if v > 1)


def _mix(rows, key):
    out = {}
    for row in rows:
        if row[key]:
            out[row[key]] = out.get(row[key], 0) + 1
    return dict(sorted(out.items()))


def _caption_stats(captions, duration):
    rows, spans, fast, outside = [], [], [], []
    for item in captions or []:
        if not isinstance(item, dict):
            raise ValueError("caption must be a dict")
        start = _num(item.get("start_s"),
                     "caption start_s")
        end = _num(item.get("end_s"), "caption end_s")
        if end <= start:
            raise ValueError("caption needs start < end")
        text = str(item.get("text") or "").strip()
        if start < 0 or end > duration + 1e-9:
            outside.append(text[:24] or "?")
        wps = len(text.split()) / (end - start)
        rows.append({"start_s": round(start, 6),
                     "end_s": round(end, 6),
                     "text": text,
                     "words_per_s": round(wps, 6)})
        spans.append((start, end))
        if wps > 4.0:
            fast.append(text[:24])
    covered, cur = 0.0, None
    for start, end in sorted(spans):
        start, end = max(0.0, start), min(duration, end)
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
    return rows, round(covered / duration, 6), \
        fast, sorted(set(outside))


def slatelog_compile(title, lines, setups, takes,
                     cameras, duration_s,
                     captions=None):
    """Compile a declared lined-script take-log
    contract.

    Searched first: scriptbreak compiles the
    breakdown (sluglines, element tags, starter
    coverage) and shootcal the calendar, but
    nothing compiled the lined script itself:
    coverage spans anchored to dialogue lines on
    master/coverage tracks, off-camera lines,
    take ratings circle/keep/hold/ng, per-take
    camera reports and wrap reconciliation into
    an ALE-style export. This gate does that
    deterministically. Structural problems raise;
    contract violations are measured. An unlined
    dialogue line, a shot setup with no usable
    take and a circled take with no camera report
    block; an unshot setup only warns."""
    if not isinstance(title, str) or not title.strip():
        raise ValueError("slatelog title required")
    duration = _num(duration_s, "duration_s")
    if duration <= 0:
        raise ValueError("duration_s must be positive")
    for name, value in (("lines", lines),
                        ("setups", setups),
                        ("takes", takes),
                        ("cameras", cameras),
                        ("captions", captions)):
        if value is not None and (
                not isinstance(value, (list, tuple))
                or len(value) > SLATELOG_MAX_ITEMS):
            raise ValueError("%s must be a list" % name)

    line_rows, bad_lines = [], []
    for pos, item in enumerate(lines or []):
        if not isinstance(item, dict):
            raise ValueError("line must be a dict")
        lid = _text(item, "id")
        scene = _text(item, "scene", "scene_id")
        kind = _text(item, "kind").lower()
        raw = item.get("eighths",
                       item.get("page_eighths"))
        eighths = (_num(raw, "line eighths")
                   if raw is not None else None)
        if eighths is None or eighths <= 0 \
                or kind not in SLATELOG_LINE_KINDS \
                or not lid or not scene:
            bad_lines.append(lid or "?")
        line_rows.append({
            "id": lid, "label": _text(item, "label"),
            "index": pos, "scene": scene, "kind": kind,
            "speaker": _text(item, "speaker"),
            "eighths": round(eighths or 0.0, 6),
            "covered_by": [], "master_by": [],
            "off_camera_in": []})
    line_by_id = _first_by_id(line_rows)

    setup_rows, bad_setups = [], []
    unknown_lines, off_outside, scene_mismatch = \
        [], [], []
    for item in setups or []:
        if not isinstance(item, dict):
            raise ValueError("setup must be a dict")
        sid = _text(item, "id")
        scene = _text(item, "scene", "scene_id")
        track = _text(item, "track").lower()
        start_id = _text(item, "line_start",
                         "start_line")
        end_id = _text(item, "line_end", "end_line")
        off_camera = _id_list(item.get("off_camera"))
        bad = track not in SLATELOG_TRACKS \
            or not sid or not scene \
            or not start_id or not end_id
        start_row = line_by_id.get(start_id)
        end_row = line_by_id.get(end_id)
        for ref, row in ((start_id, start_row),
                         (end_id, end_row)):
            if ref and row is None:
                unknown_lines.append(
                    "%s:%s" % (sid or "?", ref))
        span = []
        if start_row is not None and end_row is not None:
            if end_row["index"] < start_row["index"]:
                bad = True
            else:
                span = line_rows[start_row["index"]:
                                 end_row["index"] + 1]
        for row in span:
            if row["scene"] != scene:
                scene_mismatch.append(
                    "%s:%s" % (sid or "?", row["id"]))
            if sid not in row["covered_by"]:
                row["covered_by"].append(sid)
            if track == "master" \
                    and sid not in row["master_by"]:
                row["master_by"].append(sid)
        span_ids = [r["id"] for r in span]
        for oid in off_camera:
            if oid not in line_by_id:
                unknown_lines.append(
                    "%s:%s" % (sid or "?", oid))
            elif oid not in span_ids:
                off_outside.append(
                    "%s:%s" % (sid or "?", oid))
            else:
                line_by_id[oid]["off_camera_in"].append(
                    sid)
        if bad:
            bad_setups.append(sid or "?")
        setup_rows.append({
            "id": sid, "label": _text(item, "label"),
            "scene": scene, "track": track,
            "shot": _text(item, "shot"),
            "line_start": start_id, "line_end": end_id,
            "line_ids": span_ids,
            "line_count": len(span_ids),
            "eighths": round(sum(
                r["eighths"] for r in span), 6),
            "off_camera": off_camera,
            "take_ids": [], "take_count": 0,
            "ratings": {}, "usable": 0, "circled": [],
            "stills": 0, "camera_reports": 0})
    setup_by_id = _first_by_id(setup_rows)

    take_rows, bad_takes = [], []
    unknown_setups, missing_take = [], []
    for item in takes or []:
        if not isinstance(item, dict):
            raise ValueError("take must be a dict")
        tid = _text(item, "id")
        setup_id = _text(item, "setup", "setup_id")
        rating = _text(item, "rating").lower() \
            .replace("n/g", "ng") \
            .replace("circled", "circle")
        raw_no = item.get("take_no", item.get("take"))
        take_no = (_num(raw_no, "take number")
                   if raw_no is not None else None)
        timecode = _text(item, "timecode")
        raw_dur = item.get("duration_s")
        take_dur = (_num(raw_dur, "take duration_s")
                    if raw_dur is not None else None)
        raw_stills = item.get(
            "stills", item.get("continuity_stills"))
        if isinstance(raw_stills, (list, tuple)):
            stills = len(raw_stills)
        elif raw_stills is None:
            stills = 0
        else:
            stills = int(_num(raw_stills,
                              "continuity stills"))
        bad = rating not in SLATELOG_RATINGS \
            or take_no is None or take_no <= 0 \
            or take_no != int(take_no) \
            or (take_dur is not None and take_dur <= 0) \
            or stills < 0 or not tid or not setup_id
        if stills < 0:
            stills = 0
        if bad:
            bad_takes.append(tid or "?")
        setup = setup_by_id.get(setup_id)
        if setup_id and setup is None:
            unknown_setups.append(
                "%s:%s" % (tid or "?", setup_id))
        missing = [name for name, absent in (
            ("timecode", not timecode),
            ("duration_s", take_dur is None)) if absent]
        if missing:
            missing_take.append(
                "%s:%s" % (tid or "?", "+".join(missing)))
        row = {"id": tid, "label": _text(item, "label"),
               "setup": setup_id,
               "take_no": int(take_no or 0),
               "rating": rating,
               "usable": rating in SLATELOG_USABLE,
               "timecode": timecode,
               "duration_s": (round(take_dur, 6)
                              if take_dur is not None
                              else None),
               "stills": stills, "camera_ids": [],
               "missing": missing}
        take_rows.append(row)
        if setup is not None:
            setup["take_ids"].append(tid)
            setup["ratings"][rating] = \
                setup["ratings"].get(rating, 0) + 1
            if row["usable"]:
                setup["usable"] += 1
            if rating == "circle":
                setup["circled"].append(tid)
            setup["stills"] += stills
    take_by_id = _first_by_id(take_rows)
    for setup in setup_rows:
        setup["take_count"] = len(setup["take_ids"])
        setup["ratings"] = dict(sorted(
            setup["ratings"].items()))

    camera_rows, bad_cameras = [], []
    unknown_takes, missing_camera = [], []
    camera_keys = {}
    ranges = (("focal_mm", 4, 2000),
              ("aperture", 0.5, 64),
              ("iso", 25, 409600),
              ("color_temp_k", 1000, 20000))
    for item in cameras or []:
        if not isinstance(item, dict):
            raise ValueError("camera must be a dict")
        cid = _text(item, "id")
        take_id = _text(item, "take", "take_id")
        camera = _text(item, "camera") or cid
        values = {}
        bad = not cid or not take_id or not camera
        for key, lo, hi in ranges:
            raw = item.get(key)
            values[key] = (_num(raw, key)
                           if raw is not None else None)
            if values[key] is not None \
                    and not lo <= values[key] <= hi:
                bad = True
        if bad:
            bad_cameras.append(cid or "?")
        take = take_by_id.get(take_id)
        if take_id and take is None:
            unknown_takes.append(
                "%s:%s" % (cid or "?", take_id))
        roll = _text(item, "roll")
        missing = [name for name, value in (
            ("focal_mm", values["focal_mm"]),
            ("aperture", values["aperture"]),
            ("iso", values["iso"]),
            ("roll", roll or None)) if value is None]
        if missing:
            missing_camera.append(
                "%s:%s" % (cid or "?", "+".join(missing)))
        camera_keys.setdefault(
            (take_id, camera), []).append(cid)
        camera_rows.append({
            "id": cid, "label": _text(item, "label"),
            "take": take_id, "camera": camera,
            "roll": roll,
            "focal_mm": values["focal_mm"],
            "aperture": values["aperture"],
            "iso": values["iso"],
            "color_temp_k": values["color_temp_k"],
            "lut": _text(item, "lut"),
            "filtration": _text(item, "filtration"),
            "movement": _text(item, "movement"),
            "missing": missing})
        if take is not None:
            take["camera_ids"].append(cid)
            setup = setup_by_id.get(take["setup"])
            if setup is not None:
                setup["camera_reports"] += 1
    duplicate_camera = sorted(
        "%s:%s" % key for key, ids
        in camera_keys.items() if len(ids) > 1)
    take_numbers = {}
    for row in take_rows:
        take_numbers.setdefault(
            (row["setup"], row["take_no"]),
            []).append(row["id"])
    duplicate_numbers = sorted(
        "%s:%d" % key for key, ids
        in take_numbers.items() if len(ids) > 1)

    caption_rows, caption_coverage, fast, outside = \
        _caption_stats(captions, duration)

    labels = {}
    all_rows = line_rows + setup_rows + take_rows \
        + camera_rows
    for row in all_rows:
        if row["label"]:
            labels.setdefault(
                row["label"].lower(), []).append(row["id"])

    scenes = {}
    for row in line_rows:
        slot = scenes.setdefault(row["scene"], {
            "scene": row["scene"], "lines": 0,
            "dialogue": 0, "eighths": 0.0,
            "setups": 0, "takes": 0, "circled": 0,
            "uncovered_dialogue": []})
        slot["lines"] += 1
        slot["eighths"] = round(
            slot["eighths"] + row["eighths"], 6)
        if row["kind"] == "dialogue":
            slot["dialogue"] += 1
            if not row["covered_by"]:
                slot["uncovered_dialogue"].append(
                    row["id"])
    for setup in setup_rows:
        slot = scenes.setdefault(setup["scene"], {
            "scene": setup["scene"], "lines": 0,
            "dialogue": 0, "eighths": 0.0,
            "setups": 0, "takes": 0, "circled": 0,
            "uncovered_dialogue": []})
        slot["setups"] += 1
        slot["takes"] += setup["take_count"]
        slot["circled"] += len(setup["circled"])
    scene_rows = [scenes[k] for k in sorted(scenes)]
    rating_mix = _mix(take_rows, "rating")

    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "lines": line_rows, "setups": setup_rows,
        "takes": take_rows, "cameras": camera_rows,
        "scenes": scene_rows, "captions": caption_rows,
        "stats": {
            "lines": len(line_rows),
            "setups": len(setup_rows),
            "takes": len(take_rows),
            "cameras": len(camera_rows),
            "scenes": len(scene_rows),
            "total_eighths": round(sum(
                r["eighths"] for r in line_rows), 6),
            "kind_mix": _mix(line_rows, "kind"),
            "track_mix": _mix(setup_rows, "track"),
            "rating_mix": rating_mix,
            "usable_takes": sum(
                1 for t in take_rows if t["usable"]),
            "circled_takes": rating_mix.get("circle", 0),
            "stills": sum(t["stills"] for t in take_rows),
            "covered_lines": sum(
                1 for r in line_rows if r["covered_by"]),
            "line_coverage": {
                r["id"]: list(r["covered_by"])
                for r in line_rows},
            "uncovered_dialogue": [
                r["id"] for r in line_rows
                if r["kind"] == "dialogue"
                and not r["covered_by"]],
            "uncovered_action": [
                r["id"] for r in line_rows
                if r["kind"] == "action"
                and not r["covered_by"]],
            "no_master": [
                r["id"] for r in line_rows
                if r["kind"] == "dialogue"
                and r["covered_by"] and not r["master_by"]],
            "unshot_setups": [
                s["id"] for s in setup_rows
                if not s["take_count"]],
            "no_usable": [
                s["id"] for s in setup_rows
                if s["take_count"] and not s["usable"]],
            "circled_no_camera": [
                t["id"] for t in take_rows
                if t["rating"] == "circle"
                and not t["camera_ids"]],
            "circled_no_still": [
                t["id"] for t in take_rows
                if t["rating"] == "circle"
                and not t["stills"]],
            "usable_no_camera": [
                t["id"] for t in take_rows
                if t["usable"] and not t["camera_ids"]],
            "duplicate_take_numbers": duplicate_numbers,
            "duplicate_camera_reports":
                duplicate_camera,
            "unknown_lines": sorted(set(unknown_lines)),
            "unknown_setups": sorted(set(unknown_setups)),
            "unknown_takes": sorted(set(unknown_takes)),
            "off_camera_outside": sorted(set(off_outside)),
            "scene_mismatch": sorted(
                set(scene_mismatch)),
            "missing_take_fields": missing_take,
            "missing_camera_fields": missing_camera,
            "bad_lines": sorted(set(bad_lines)),
            "bad_setups": sorted(set(bad_setups)),
            "bad_takes": sorted(set(bad_takes)),
            "bad_cameras": sorted(set(bad_cameras)),
            "duplicate_lines": _duplicates(
                [r["id"] for r in line_rows]),
            "duplicate_setups": _duplicates(
                [r["id"] for r in setup_rows]),
            "duplicate_takes": _duplicates(
                [r["id"] for r in take_rows]),
            "duplicate_cameras": _duplicates(
                [r["id"] for r in camera_rows]),
            "timeline_outside": outside,
            "unlabelled": [r["id"] for r in all_rows
                           if not r["label"]],
            "duplicate_labels": {
                k: v for k, v in sorted(labels.items())
                if len(v) > 1},
            "caption_coverage": caption_coverage,
            "fast_captions": fast,
            "no_lines": not line_rows,
            "no_setups": not setup_rows,
            "no_takes": not take_rows}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def slatelog_at(title, lines, setups, takes, cameras,
                duration_s, setup_id, **kwargs):
    """Take-log row for one setup (or the wrap
    reconciliation summary); unknown setup
    refused."""
    req = slatelog_compile(
        title, lines, setups, takes, cameras,
        duration_s, **kwargs)
    wanted = str(setup_id or "").strip()
    if wanted.lower() == "wrap":
        st = req["stats"]
        return {"wrap": {
            "uncovered_dialogue":
                st["uncovered_dialogue"],
            "unshot_setups": st["unshot_setups"],
            "no_usable": st["no_usable"],
            "circled_no_camera":
                st["circled_no_camera"],
            "duplicate_take_numbers":
                st["duplicate_take_numbers"],
            "duplicate_camera_reports":
                st["duplicate_camera_reports"],
            "missing_take_fields":
                st["missing_take_fields"],
            "missing_camera_fields":
                st["missing_camera_fields"]},
            "setup_count": st["setups"]}
    for row in req["setups"]:
        if row["id"] == wanted:
            return {"setup": dict(row),
                    "takes": [dict(t) for t in
                              req["takes"]
                              if t["setup"] == wanted]}
    raise ValueError("unknown setup %r" % (setup_id,))


def slatelog_takes_json_text(
        title, lines, setups, takes, cameras,
        duration_s, **kwargs):
    """Take log as JSON text, ALE-style rows
    included (one row per camera report)."""
    req = slatelog_compile(
        title, lines, setups, takes, cameras,
        duration_s, **kwargs)
    take_by_id = {t["id"]: t for t in req["takes"]}
    setup_by_id = {s["id"]: s for s in req["setups"]}
    ale_rows = []
    for cam in req["cameras"]:
        take = take_by_id.get(cam["take"], {})
        setup = setup_by_id.get(take.get("setup"), {})
        ale_rows.append({
            "scene": setup.get("scene", ""),
            "setup": take.get("setup", ""),
            "take": cam["take"],
            "take_no": take.get("take_no"),
            "rating": take.get("rating", ""),
            "timecode": take.get("timecode", ""),
            "camera": cam["camera"],
            "roll": cam["roll"],
            "focal_mm": cam["focal_mm"],
            "aperture": cam["aperture"],
            "iso": cam["iso"],
            "color_temp_k": cam["color_temp_k"],
            "lut": cam["lut"],
            "movement": cam["movement"]})
    payload = {"title": req["title"],
               "duration_s": req["duration_s"],
               "lines": req["stats"]["lines"],
               "setups": req["stats"]["setups"],
               "takes": req["stats"]["takes"],
               "cameras": req["stats"]["cameras"],
               "total_eighths":
                   req["stats"]["total_eighths"],
               "rating_mix":
                   req["stats"]["rating_mix"],
               "uncovered_dialogue":
                   req["stats"]["uncovered_dialogue"],
               "sha256": req["sha256"],
               "line_rows": req["lines"],
               "setup_rows": req["setups"],
               "take_rows": req["takes"],
               "camera_rows": req["cameras"],
               "scene_rows": req["scenes"],
               "ale_rows": ale_rows}
    return json.dumps(payload, indent=2,
                      ensure_ascii=False) + "\n"


def slatelog_takes_csv_text(
        title, lines, setups, takes, cameras,
        duration_s, **kwargs):
    """One ALE-style row per camera report as
    CSV, plus a totals row."""
    payload = json.loads(slatelog_takes_json_text(
        title, lines, setups, takes, cameras,
        duration_s, **kwargs))
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(["scene", "setup", "take",
                     "take_no", "rating", "timecode",
                     "camera", "roll", "focal_mm",
                     "aperture", "iso",
                     "color_temp_k", "lut",
                     "movement"])
    for row in payload["ale_rows"]:
        writer.writerow(
            [row["scene"], row["setup"], row["take"],
             row["take_no"], row["rating"],
             row["timecode"], row["camera"],
             row["roll"], row["focal_mm"],
             row["aperture"], row["iso"],
             row["color_temp_k"], row["lut"],
             row["movement"]])
    writer.writerow(
        ["total", payload["setups"],
         payload["takes"], "", payload["rating_mix"],
         "", payload["cameras"], "", "", "", "",
         "", "", ""])
    return buffer.getvalue()


def slatelog_chapters_text(
        title, lines, setups, takes, cameras,
        duration_s, **kwargs):
    """One chapter line per setup + totals line."""
    req = slatelog_compile(
        title, lines, setups, takes, cameras,
        duration_s, **kwargs)
    rows = []
    for row in req["setups"]:
        rows.append(
            "setup %s %s %s lines %s-%s (%d) "
            "eighths %.0f takes %d ratings %s "
            "circled %s %s"
            % (row["id"], row["scene"], row["track"],
               row["line_start"], row["line_end"],
               row["line_count"], row["eighths"],
               row["take_count"], row["ratings"],
               ",".join(row["circled"]) or "none",
               row["label"]))
    st = req["stats"]
    rows.append(
        "lines %d setups %d takes %d cameras %d "
        "ratings %s uncovered-dialogue %s "
        "captions %.0f%%"
        % (st["lines"], st["setups"], st["takes"],
           st["cameras"], st["rating_mix"],
           st["uncovered_dialogue"] or "none",
           100 * st["caption_coverage"]))
    return "\n".join(rows) + "\n"


def slatelog_manifest_text(
        title, lines, setups, takes, cameras,
        duration_s, **kwargs):
    """Take-log manifest with wrap reconciliation."""
    req = slatelog_compile(
        title, lines, setups, takes, cameras,
        duration_s, **kwargs)
    st = req["stats"]
    rows = ["# slatelog %s %.3fs %d lines "
            "%d setups %d takes %d cameras "
            "ratings %s captions %.0f%% sha %s"
            % (req["title"], req["duration_s"],
               st["lines"], st["setups"],
               st["takes"], st["cameras"],
               st["rating_mix"],
               100 * st["caption_coverage"],
               req["sha256"][:16])]
    for row in req["lines"]:
        rows.append(
            "line %s %s %s eighths %.0f covered %s "
            "off-camera %s %s"
            % (row["id"], row["scene"], row["kind"],
               row["eighths"],
               ",".join(row["covered_by"]) or "none",
               ",".join(row["off_camera_in"])
               or "none", row["label"]))
    for row in req["setups"]:
        rows.append(
            "setup %s %s %s span %s-%s takes %s "
            "usable %d stills %d cameras %d %s"
            % (row["id"], row["scene"], row["track"],
               row["line_start"], row["line_end"],
               ",".join(row["take_ids"]) or "none",
               row["usable"], row["stills"],
               row["camera_reports"], row["label"]))
    rows.append(
        "wrap uncovered-dialogue %s unshot %s "
        "no-usable %s circled-no-camera %s "
        "duplicate-take-numbers %s "
        "duplicate-camera-reports %s"
        % (st["uncovered_dialogue"] or "none",
           st["unshot_setups"] or "none",
           st["no_usable"] or "none",
           st["circled_no_camera"] or "none",
           st["duplicate_take_numbers"] or "none",
           st["duplicate_camera_reports"] or "none"))
    return "\n".join(rows) + "\n"


def slatelog_png_bytes(
        title, lines, setups, takes, cameras,
        duration_s, **kwargs):
    """Setup columns + line coverage lanes."""
    from PIL import Image, ImageDraw
    req = slatelog_compile(
        title, lines, setups, takes, cameras,
        duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 560), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "slatelog %s: %d lines %d setups "
              "%d takes %d cameras ratings %s"
              % (req["title"], st["lines"],
                 st["setups"], st["takes"],
                 st["cameras"], st["rating_mix"]),
              fill=(240, 240, 245))
    rows = req["setups"][:7]
    col_w = 1000 // max(1, len(rows))
    palette = [(43, 76, 155), (46, 127, 168),
               (53, 165, 140), (127, 176, 105),
               (233, 196, 106), (190, 90, 70),
               (130, 90, 170)]
    peak = max([r["take_count"] for r in rows] + [1])
    for index, row in enumerate(rows):
        x = 50 + index * col_w
        draw.rectangle([x, 60, x + col_w - 12, 330],
                       outline=(240, 240, 245), width=1)
        bar_h = int(90 * row["take_count"] / peak)
        draw.rectangle(
            [x + 8, 260 - bar_h, x + col_w - 20, 260],
            fill=palette[index % len(palette)])
        draw.text((x + 8, 70),
                  "%s %s" % (row["id"], row["scene"]),
                  fill=(240, 240, 245))
        draw.text((x + 8, 90), row["track"][:16],
                  fill=(200, 200, 215))
        draw.text((x + 8, 110),
                  "lines %s-%s" % (row["line_start"],
                                   row["line_end"]),
                  fill=(200, 200, 215))
        draw.text((x + 8, 130),
                  "takes %d use %d"
                  % (row["take_count"], row["usable"]),
                  fill=(200, 200, 215))
        draw.text((x + 8, 268),
                  "circ %s" % (
                      ",".join(row["circled"])[:14]
                      or "none"),
                  fill=(160, 160, 175))
        draw.text((x + 8, 286), row["label"][:16],
                  fill=(160, 160, 175))
    y = 356
    lane_rows = req["lines"][:8]
    lane_w = 860 // max(1, len(lane_rows))
    for setup in rows[:5]:
        draw.text((50, y), "setup %s" % setup["id"],
                  fill=(240, 240, 245))
        for index, line in enumerate(lane_rows):
            x = 190 + index * lane_w
            if line["id"] in setup["line_ids"]:
                fill = (233, 196, 106) if \
                    line["id"] in setup["off_camera"] \
                    else (53, 165, 140)
                draw.rectangle(
                    [x, y, x + lane_w - 12, y + 12],
                    fill=fill)
            else:
                draw.rectangle(
                    [x, y, x + lane_w - 12, y + 12],
                    outline=(90, 90, 105), width=1)
        y += 22
    notes = [
        "uncovered-dialogue %s unshot %s "
        "no-usable %s captions %.0f%%"
        % (st["uncovered_dialogue"] or "none",
           st["unshot_setups"] or "none",
           st["no_usable"] or "none",
           100 * st["caption_coverage"]),
        "slatelog sha %s" % req["sha256"][:16]]
    y = 500
    for note in notes:
        draw.text((30, y), note[:96],
                  fill=(180, 240, 200))
        y += 18
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def slatelog_svg_text(
        title, lines, setups, takes, cameras,
        duration_s, **kwargs):
    """Setup blocks + ratings as SVG."""
    req = slatelog_compile(
        title, lines, setups, takes, cameras,
        duration_s, **kwargs)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="320">',
           '<rect width="1100" height="320" '
           'fill="#181820"/>']
    rows = req["setups"][:7]
    col_w = 1000 // max(1, len(rows))
    peak = max([r["take_count"] for r in rows] + [1])
    for index, row in enumerate(rows):
        x = 50 + index * col_w
        bar_h = int(140 * row["take_count"] / peak)
        out.append(
            '<rect id="setup-%s" x="%d" y="%d" '
            'width="%d" height="%d" fill="#2e7fa8"/>'
            % (row["id"], x, 220 - bar_h,
               col_w - 12, bar_h))
        out.append(
            '<text x="%d" y="244" fill="#f0f0f5" '
            'font-size="12">%s %s %d takes</text>'
            % (x + 4, row["id"], row["track"],
               row["take_count"]))
        out.append(
            '<text x="%d" y="262" fill="#a0a0af" '
            'font-size="11">%s usable %d</text>'
            % (x + 4, row["scene"], row["usable"]))
    out.append(
        '<text x="30" y="292" fill="#b4f0c8" '
        'font-size="13">slatelog %s: %d lines, '
        '%d setups, %d takes, ratings %s</text>'
        % (req["title"], req["stats"]["lines"],
           req["stats"]["setups"],
           req["stats"]["takes"],
           req["stats"]["rating_mix"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _compile_kwargs(d):
    return {"captions": d.get("captions")}


# (code, severity, stats keys, message, hint, guarantee)
_FINDING_RULES = (
    ("slatelog-unknown-line", "error",
     ("unknown_lines",),
     "setup span on unknown line(s) %s",
     "anchor spans to declared lines", "coverage"),
    ("slatelog-unknown-setup", "error",
     ("unknown_setups",),
     "take on unknown setup(s) %s",
     "log takes against declared setups", "takes"),
    ("slatelog-unknown-take", "error",
     ("unknown_takes",),
     "camera report on unknown take(s) %s",
     "report cameras for declared takes", "cameras"),
    ("slatelog-off-camera-outside", "error",
     ("off_camera_outside",),
     "off-camera line(s) outside the setup span %s",
     "mark off-camera only inside the lined span",
     "coverage"),
    ("slatelog-scene-mismatch", "error",
     ("scene_mismatch",),
     "setup span crosses scene(s) %s",
     "one scene per lined span", "coverage"),
    ("slatelog-uncovered-dialogue", "error",
     ("uncovered_dialogue",),
     "dialogue line(s) with no coverage %s",
     "line every dialogue line into a master or "
     "coverage setup", "coverage"),
    ("slatelog-no-usable-take", "error",
     ("no_usable",),
     "shot setup(s) with no usable (circle/keep) "
     "take %s",
     "shoot or circle a usable take before wrap",
     "takes"),
    ("slatelog-circled-no-camera", "error",
     ("circled_no_camera",),
     "circled take(s) with no camera report %s",
     "log camera parameters for every circled take",
     "cameras"),
    ("slatelog-duplicate-take-number", "error",
     ("duplicate_take_numbers",),
     "take number(s) reused in a setup %s",
     "one take number per take in a setup", "wrap"),
    ("slatelog-duplicate-camera-report", "error",
     ("duplicate_camera_reports",),
     "camera report(s) duplicated for a take %s",
     "one report per camera per take", "wrap"),
    ("slatelog-unlabelled", "warning",
     ("unlabelled",),
     "unlabelled id(s) %s",
     "label every line/setup/take/camera", "lines"),
    ("slatelog-uncovered-action", "warning",
     ("uncovered_action",),
     "action line(s) with no coverage %s",
     "line action lines or accept them unshot",
     "coverage"),
    ("slatelog-no-master", "warning",
     ("no_master",),
     "dialogue line(s) covered only by coverage, "
     "no master %s",
     "shoot a master or accept coverage-only "
     "dialogue", "coverage"),
    ("slatelog-unshot-setup", "warning",
     ("unshot_setups",),
     "setup(s) with no takes yet %s",
     "shoot the setup or drop it before wrap",
     "takes"),
    ("slatelog-circled-no-still", "warning",
     ("circled_no_still",),
     "circled take(s) with no continuity still %s",
     "tie a continuity still to every circled take",
     "takes"),
    ("slatelog-missing-take-fields", "warning",
     ("missing_take_fields",),
     "take(s) missing fields %s",
     "fill timecode and duration before wrap",
     "wrap"),
    ("slatelog-missing-camera-fields", "warning",
     ("missing_camera_fields",),
     "camera report(s) missing fields %s",
     "fill focal/aperture/ISO/roll before wrap",
     "wrap"),
    ("slatelog-duplicate-label", "warning",
     ("duplicate_labels",),
     "label(s) shared: %s",
     "one label per take-log row", "lines"),
    ("slatelog-fast-caption", "warning",
     ("fast_captions",),
     "caption(s) over 4 words/s: %s",
     "slow captions to reading speed", "captioned"),
)


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    log = d.get("log") if isinstance(d, dict) else None
    if not isinstance(log, dict) \
            or not str(log.get("name") or "").strip():
        add("slatelog-log-undeclared", "error",
            "take log name not declared",
            "declare log {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("slatelog-licence", "error",
            "licence %r is not contract-only "
            "(SlateX digital script supervision, "
            "licence UNVERIFIED, record-only lead; "
            "house pattern keeps the host outside, "
            "no code copied)" % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = slatelog_compile(
            d.get("title"), d.get("lines"),
            d.get("setups"), d.get("takes"),
            d.get("cameras"), d.get("duration_s"),
            **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("slatelog-invalid-input", "error", str(exc),
            "declare lines/setups/takes/cameras "
            "the compiler can hold", "lines")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"lines": st["lines"],
                 "setups": st["setups"],
                 "takes": st["takes"],
                 "cameras": st["cameras"],
                 "rating_mix": st["rating_mix"],
                 "sha256": proof["sha256"]}
        if st["no_lines"] or st["no_setups"] \
                or st["no_takes"]:
            add("slatelog-empty", "error",
                "no lines, setups or takes declared",
                "declare lines, setups and takes",
                "lines")
        dup = (st["duplicate_lines"]
               + st["duplicate_setups"]
               + st["duplicate_takes"]
               + st["duplicate_cameras"])
        if dup:
            add("slatelog-duplicate-id", "error",
                "duplicate id(s) %s" % (dup,),
                "one id per line/setup/take/camera",
                "lines")
        if st["bad_lines"] or st["bad_setups"] \
                or st["bad_takes"] \
                or st["bad_cameras"]:
            add("slatelog-bad-input", "error",
                "bad line/setup/take/camera "
                "%s %s %s %s"
                % (st["bad_lines"], st["bad_setups"],
                   st["bad_takes"], st["bad_cameras"]),
                "ids, line kind dialogue|action, "
                "eighths > 0, track master|coverage, "
                "rating circle|keep|hold|ng, "
                "camera values in range", "lines")
        for code, severity, keys, message, hint, \
                guarantee in _FINDING_RULES[:10]:
            value = st[keys[0]]
            if value:
                add(code, severity, message % (value,),
                    hint, guarantee)
        if st["timeline_outside"]:
            add("slatelog-timeline-outside", "error",
                "caption outside the %.3fs piece: %s"
                % (proof["duration_s"],
                   st["timeline_outside"][:8]),
                "keep captions inside the duration",
                "captioned")
        if st["caption_coverage"] < 0.5:
            add("slatelog-caption-coverage", "error",
                "captions cover only %.0f%% of the "
                "timeline"
                % (100 * st["caption_coverage"]),
                "caption at least half the timeline",
                "captioned")
        for code, severity, keys, message, hint, \
                guarantee in _FINDING_RULES[10:]:
            value = st[keys[0]]
            if value:
                shown = value[:8] if code in (
                    "slatelog-missing-take-fields",
                    "slatelog-missing-camera-fields") \
                    else value
                add(code, severity, message % (shown,),
                    hint, guarantee)
        if complete:
            if rendered != proof:
                add("slatelog-rendered-mismatch",
                    "error",
                    "rendered slatelog compile "
                    "differs from slatelog_compile "
                    "output",
                    "ship slatelog_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in SLATELOG_STATUSES:
        add("slatelog-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("slatelog-output-failed", "error",
            "slatelog marked failed",
            "recompile the take log; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "slatelog", raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(_raw_findings,
                          _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, "slatelog",
        ("log", "licence", "title", "lines",
         "setups", "takes", "cameras",
         "duration_s"),
        _compile_kwargs)


def slatelog_plan(d):
    """Plan the slatelog gate. ``d`` is
    {"log": {"name"}, "licence":
    "contract-only", "title", "lines",
    "setups", "takes", "cameras",
    "duration_s", "captions",
    "rendered": <slatelog_compile output>,
    "status", "accepted": [...]}. Ready needs
    zero errors AND completeness AND
    verification."""
    return _gate_plan("slatelog", _normalise,
                      _evaluate, d)


def slatelog_check(plan):
    """Validate a :func:`slatelog_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("slatelog", "a",
                       _evaluate,
                       slatelog_coverage, plan)


def slatelog_report(plan):
    """Gate result + per-code counts for one piece."""
    return _gate_report(slatelog_check,
                        slatelog_text, plan)


def slatelog_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("slatelog",
                      slatelog_check, plan)


def slatelog_coverage():
    """The seven slatelog guarantees, all
    enforced, plus honest pipeline coverage: the
    Pen compiles the declared take log itself
    (lined coverage spans, off-camera lines,
    take ratings, per-take camera reports, wrap
    reconciliation, ALE-style JSON/CSV, caption
    coverage); the SlateX host (licence
    UNVERIFIED, contract only by house pattern),
    screenplay import and host file write stay
    outside."""
    return _gate_coverage(
        SLATELOG_GUARANTEES, [
            ("declared", "covered",
             "take log, contract-only licence"),
            ("lines", "covered",
             "kinds, scenes, page-eighths"),
            ("coverage", "covered",
             "master/coverage spans, off-camera"),
            ("takes", "covered",
             "ratings, usable, stills"),
            ("cameras", "covered",
             "per-take reports, ALE export"),
            ("wrap", "covered",
             "reconciliation, conflicts, missing"),
            ("captioned", "covered",
             "coverage, reading speed, renders")])


def _handler(payload):
    """حزمة كاملة، أو {log, licence, title, lines,
    setups, takes, cameras, duration_s} فيُجمَّع
    هنا (mode: "measure")؛ بلا مخرج تُحكم الحزمة
    كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "slatelog needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("lines") is None \
                or bundle.get("setups") is None \
                or bundle.get("takes") is None \
                or bundle.get("cameras") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "slatelog needs rendered, or "
                "title+lines+setups+takes+cameras+"
                "duration_s")
        bundle["rendered"] = slatelog_compile(
            bundle["title"], bundle["lines"],
            bundle["setups"], bundle["takes"],
            bundle["cameras"], bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = slatelog_report(slatelog_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة سجل الكلاكيت واللقطات: سطور سيناريو "
        "معلنة بحوار وحركة وأثمان صفحة وإعدادات "
        "master وcoverage بمديات سطور وخارج كادر "
        "ولقطات بتقييمات circle وkeep وhold وng "
        "وتقارير كاميرا لكل لقطة تُجمَّع إلى تغطية "
        "لكل سطر وتصدير ALE JSON وCSV ومصالحة "
        "wrap، والمجهول والمكرر وحوار بلا تغطية "
        "وإعداد بلا لقطة صالحة ودائرة بلا تقرير "
        "كاميرا يحظرون، وورقة إعدادات PNG ومخطط "
        "SVG وفصول وبيان قبل الشحن "
        "(slatelog lined script take log slate "
        "coverage spans off-camera circle keep hold "
        "ng camera report ale wrap reconciliation)",
        "log{name}, licence, title, lines, setups, "
        "takes, cameras, duration_s, captions?, "
        "rendered? | title+lines+setups+takes+"
        "cameras+duration_s, accepted?"),
}
