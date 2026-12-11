"""بوابة جسر FLA/XFL (film.flabridge).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``flabridge`` في القلم الحي (run161): تقرير
توافق تبادل معلن بين صيغة fla أو xfl والصيغة
الأصلية (.ltoon في الإثبات) — عناصر رسم وتحريك
بمعرف ووسم ونوع (vector/bitmap/gradient_fill/
gradient_stroke/symbol/motion_tween/shape_tween/
bone/pin/camera/light/effect/sound/actionscript/
other) واتجاه import/export/both وحالة
supported/approximated/omitted وخطورة وعدد
وإطارات وملاحظة ومرجع — تُجمَّع وتُقاس بوزن
العدد لا الصف: نسب مدعوم/مقرّب/محذوف وإطاراتها
إجمالًا ولكل نوع واتجاه، وActionScript حاضر
يحظر لأنه غير مدعوم، والمحذوف عالي الخطورة
والمقرّب العالي بلا ملاحظة يحظران، ورحلة ذهاب
وعودة معلنة (تصدير ثم إعادة استيراد) لا تتدهور
صامتة: حالة أعيد استيرادها أدنى من المعلنة تحظر
والمصدّر الغائب عن الرحلة يحذّر كغير موثّق،
والمحذوف المنخفض/المتوسط والمقرّب بلا ملاحظة
وبلا وسم يحذّرون، وتغطية تعليقات مقاسة. نموذج
alvillafm/LibreToon مدروس منها (MIT حسب قائمة
GitHub، 27 نجمة، تطبيق تحريك ثنائي الأبعاد
بـRust إصدار v1.0.2 كما دوّن القلم؛ عقد فقط،
المضيف خارجًا) — لا مضيف ولا كود ولا نص مضمّن،
ولا يُدّعى أن تحليل FLA/XFL أو كتابة ملفات مضيف
شُغّلا.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل؛ بحث flabridge وLibreToon وactionscript
في white_rose لم يجد شيئًا): ``film.assetgrid``
يتتبع إصدارات الأصول ومخرجاتها المنشورة،
وتصديرات SVG والأطلس تجمّع مخرجاتها الخاصة؛
لا شيء قبلها تقرير توافق تبادل FLA/XFL معلن
بوزن العدد مع رفض ActionScript ورحلة عودة لا
تتدهور صامتة.

- :func:`flabridge_compile` تجميع تقرير الجسر.
- :func:`flabridge_at` عنصر أو نوع أو اتجاه أو خلاصة.
- :func:`flabridge_export_json_text` تصدير JSON.
- :func:`flabridge_export_csv_text` تصدير CSV.
- :func:`flabridge_png_bytes` ورقة جسر PNG.
- :func:`flabridge_svg_text` كتل عناصر SVG.
- :func:`flabridge_chapters_text` تقرير توافق
  markdown مجمع بالأنواع.
- :func:`flabridge_manifest_text` بيان الجسر.
- البوابة ``flabridge_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, items, duration_s, format,
  native_format, round_trip, captions, rendered,
  status, accepted} بسبع ضمانات. الإعفاءات بكود
  دقيق + سبب.

حد صريح: مضيف LibreToon (MIT حسب القائمة، عقد
فقط) وتحليل FLA/XFL وكتابة ملفات المضيف يبقون
خارجًا؛ البوابة تجمّع وتقيس وتحكم هنا محليًا.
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

CAPABILITY = "film.flabridge"

FLABRIDGE_GUARANTEES = (
    ("declared", "a named board and a "
     "contract-only licence declaration "
     "(alvillafm/LibreToon, MIT per GitHub "
     "listing, 27 stars, Rust 2D animation "
     "app v1.0.2; the house pattern keeps "
     "the host outside, nothing copied, and "
     "claiming another licence blocks)"),
    ("items", "each interchange item carries "
     "id, label, kind, an import/export/both "
     "direction, a supported/approximated/"
     "omitted status, count and frames "
     "affected, a note and a severity; "
     "duplicated ids and malformed items "
     "block, items without a label warn"),
    ("kinds", "kinds run vector, bitmap, "
     "gradient_fill, gradient_stroke, symbol, "
     "motion_tween, shape_tween, bone, pin, "
     "camera, light, effect, sound, "
     "actionscript and other, against a "
     "declared fla or xfl format plus the "
     "native format; unknown kinds, "
     "directions, statuses, severities, "
     "formats and references block, and any "
     "ActionScript blocks as unsupported"),
    ("compatibility", "omissions and "
     "approximations are named, never "
     "hidden: an omitted high-severity item "
     "blocks, a high-severity approximation "
     "without a note blocks while lower ones "
     "warn, and omitted low or medium items "
     "warn"),
    ("roundtrip", "the declared round trip "
     "(export, then re-import) may not lose "
     "status silently: a re-imported status "
     "ranked below the declared one blocks, "
     "unknown round-trip ids block, and "
     "exported items absent from the round "
     "trip warn as unverified"),
    ("coverage", "coverage weighs item "
     "count rather than rows: supported, "
     "approximated and omitted percentages "
     "with frames affected, overall and "
     "rolled up per kind and per direction, "
     "so a heavy omission cannot hide "
     "behind light supported rows"),
    ("exports", "timeline bounds, caption "
     "coverage and reading speed are "
     "measured and captions under half "
     "block; the compatibility report by "
     "kind, sheet, SVG, manifest and export "
     "JSON/CSV compile deterministically "
     "and are hashed"),
)
FLABRIDGE_STATUSES = ("completed", "failed")
FLABRIDGE_MAX_ITEMS = 65536
FLABRIDGE_FORMATS = ("fla", "xfl")
FLABRIDGE_KINDS = ("vector", "bitmap",
                   "gradient_fill",
                   "gradient_stroke", "symbol",
                   "motion_tween", "shape_tween",
                   "bone", "pin", "camera",
                   "light", "effect", "sound",
                   "actionscript", "other")
FLABRIDGE_DIRECTIONS = ("import", "export", "both")
FLABRIDGE_ITEM_STATUSES = ("supported",
                           "approximated", "omitted")
FLABRIDGE_STATUS_RANK = {"omitted": 0,
                         "approximated": 1,
                         "supported": 2}
FLABRIDGE_SEVERITIES = ("low", "medium", "high")
FLABRIDGE_SEVERITY_ALIASES = {
    "low": "low", "medium": "medium",
    "med": "medium", "high": "high",
    "critical": "high"}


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


def _rollup(rows_):
    total = sum(r["count"] for r in rows_)
    entry = {"items": len(rows_), "count": total,
             "frames": sum(r["frames"]
                           for r in rows_)}
    for status in FLABRIDGE_ITEM_STATUSES:
        mine = [r for r in rows_
                if r["status"] == status]
        entry[status] = len(mine)
        entry[status + "_count"] = sum(
            r["count"] for r in mine)
        entry[status + "_frames"] = sum(
            r["frames"] for r in mine)
        entry[status + "_pct"] = round(
            100.0 * entry[status + "_count"] / total,
            6) if total else 0.0
    entry["omitted_high"] = [
        r["id"] for r in rows_
        if r["status"] == "omitted"
        and r["severity"] == "high"]
    entry["actionscript"] = [
        r["id"] for r in rows_
        if r["kind"] == "actionscript"]
    return entry


def flabridge_compile(title, items, duration_s,
                      format="fla",
                      native_format=".ltoon",
                      round_trip=None,
                      captions=None):
    """Compile a declared FLA/XFL bridge report.

    Structural problems raise; contract
    violations are measured. ActionScript
    present, omitted high-severity items,
    high-severity approximations without a
    note, silent round-trip degradation,
    duplicates and unknown references block;
    omitted low/medium items, lower-severity
    approximations without a note, unverified
    round-trip items and unlabelled items
    warn."""
    if not isinstance(title, str) or not title.strip():
        raise ValueError("flabridge title required")
    duration = _num(duration_s, "duration_s")
    if duration <= 0:
        raise ValueError("duration_s must be positive")
    for name, value in (("items", items),
                        ("round_trip", round_trip),
                        ("captions", captions)):
        if value is not None and (
                not isinstance(value, (list, tuple))
                or len(value) > FLABRIDGE_MAX_ITEMS):
            raise ValueError("%s must be a list" % name)
    fmt = _text(format).lower()
    native = _text(native_format)
    bad_format = [] if fmt in FLABRIDGE_FORMATS \
        else [fmt or "?"]
    if not native:
        bad_format.append("native:?")

    rows, bad_items = [], []
    for item in items or []:
        if not isinstance(item, dict):
            raise ValueError("item must be a dict")
        iid = _text(item.get("id"))
        label = _text(item.get("label")
                      or item.get("title"))
        kind = _text(item.get("kind")).lower() \
            .replace("-", "_").replace(" ", "_")
        direction = _text(
            item.get("direction")).lower()
        status = _text(item.get("status")).lower()
        severity_raw = _text(
            item.get("severity")).lower()
        severity = FLABRIDGE_SEVERITY_ALIASES.get(
            severity_raw, severity_raw)
        note = _text(item.get("note")
                     or item.get("evidence"))
        ref = _text(item.get("ref")
                    or item.get("parent")
                    or item.get("symbol_ref"))
        count = _num(item.get("count", 1),
                     "item count")
        frames = _num(item.get("frames", 0),
                      "item frames")
        if not iid \
                or kind not in FLABRIDGE_KINDS \
                or direction \
                not in FLABRIDGE_DIRECTIONS \
                or status \
                not in FLABRIDGE_ITEM_STATUSES \
                or severity \
                not in FLABRIDGE_SEVERITIES \
                or count < 1 or count != int(count) \
                or frames < 0 \
                or frames != int(frames):
            bad_items.append(iid or "?")
        rows.append({
            "id": iid, "label": label, "kind": kind,
            "direction": direction, "status": status,
            "severity": severity, "note": note,
            "ref": ref, "count": int(count),
            "frames": int(frames)})
    ids = {r["id"] for r in rows if r["id"]}
    unknown_refs = sorted(
        {r["ref"] for r in rows
         if r["ref"] and r["ref"] not in ids})

    by_id = {}
    for row in rows:
        if row["id"] and row["id"] not in by_id:
            by_id[row["id"]] = row
    rt_rows, rt_unknown, rt_bad = [], [], []
    degraded = []
    for item in round_trip or []:
        if not isinstance(item, dict):
            raise ValueError(
                "round_trip entry must be a dict")
        rid = _text(item.get("id"))
        rstatus = _text(
            item.get("status")
            or item.get("reimport_status")).lower()
        if rid not in by_id:
            rt_unknown.append(rid or "?")
        if rstatus not in FLABRIDGE_ITEM_STATUSES:
            rt_bad.append(rid or "?")
        source = by_id.get(rid)
        is_degraded = bool(
            source is not None
            and rstatus in FLABRIDGE_STATUS_RANK
            and source["status"]
            in FLABRIDGE_STATUS_RANK
            and FLABRIDGE_STATUS_RANK[rstatus]
            < FLABRIDGE_STATUS_RANK[source["status"]])
        if is_degraded:
            degraded.append(rid)
        rt_rows.append({"id": rid, "status": rstatus,
                        "degraded": is_degraded})
    rt_ids = {r["id"] for r in rt_rows}
    rt_missing = []
    if round_trip is not None:
        rt_missing = [r["id"] for r in rows
                      if r["direction"] in (
                          "export", "both")
                      and r["id"]
                      and r["id"] not in rt_ids]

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

    kind_rollup = {}
    for kind in FLABRIDGE_KINDS:
        mine = [r for r in rows if r["kind"] == kind]
        if mine:
            kind_rollup[kind] = _rollup(mine)
    direction_rollup = {}
    for direction in FLABRIDGE_DIRECTIONS:
        mine = [r for r in rows
                if r["direction"] == direction]
        if mine:
            direction_rollup[direction] = \
                _rollup(mine)
    overall = _rollup(rows)
    labels_by_text = {}
    for row in rows:
        if row["label"]:
            labels_by_text.setdefault(
                row["label"].lower(), []).append(
                    row["id"])
    actionscript = overall["actionscript"]
    omitted_high = overall["omitted_high"]
    omitted_rest = [r["id"] for r in rows
                    if r["status"] == "omitted"
                    and r["severity"] != "high"]
    approx_no_note_high = [
        r["id"] for r in rows
        if r["status"] == "approximated"
        and not r["note"]
        and r["severity"] == "high"]
    approx_no_note_rest = [
        r["id"] for r in rows
        if r["status"] == "approximated"
        and not r["note"]
        and r["severity"] != "high"]
    omitted_no_note = [
        r["id"] for r in rows
        if r["status"] == "omitted" and not r["note"]]
    duplicate_items = _duplicates(
        [r["id"] for r in rows])
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "format": fmt,
        "native_format": native,
        "items": rows,
        "round_trip": rt_rows,
        "captions": caption_rows,
        "stats": {
            "items": len(rows),
            "total_count": overall["count"],
            "total_frames": overall["frames"],
            "kinds": len(kind_rollup),
            "supported_items": overall["supported"],
            "approximated_items":
                overall["approximated"],
            "omitted_items": overall["omitted"],
            "supported_count":
                overall["supported_count"],
            "approximated_count":
                overall["approximated_count"],
            "omitted_count": overall["omitted_count"],
            "supported_pct": overall["supported_pct"],
            "approximated_pct":
                overall["approximated_pct"],
            "omitted_pct": overall["omitted_pct"],
            "supported_frames":
                overall["supported_frames"],
            "approximated_frames":
                overall["approximated_frames"],
            "omitted_frames":
                overall["omitted_frames"],
            "status_mix": _mix(rows, "status"),
            "kind_mix": _mix(rows, "kind"),
            "direction_mix": _mix(rows, "direction"),
            "severity_mix": _mix(rows, "severity"),
            "kind_rollup": kind_rollup,
            "direction_rollup": direction_rollup,
            "actionscript_items": actionscript,
            "omitted_high": omitted_high,
            "omitted_rest": omitted_rest,
            "approximated_no_note_high":
                approx_no_note_high,
            "approximated_no_note_rest":
                approx_no_note_rest,
            "omitted_no_note": omitted_no_note,
            "round_trip_degraded": degraded,
            "round_trip_missing": rt_missing,
            "round_trip_unknown": sorted(
                set(rt_unknown)),
            "round_trip_bad": sorted(set(rt_bad)),
            "bad_format": bad_format,
            "unknown_refs": unknown_refs,
            "bad_items": sorted(set(bad_items)),
            "duplicate_items": duplicate_items,
            "timeline_outside": sorted(
                set(timeline_outside)),
            "unlabelled": [r["id"] for r in rows
                           if not r["label"]],
            "duplicate_label_text": {
                k: v for k, v in sorted(
                    labels_by_text.items())
                if len(v) > 1},
            "caption_coverage": round(
                _union_seconds(cspans, duration)
                / duration, 6),
            "fast_captions": fast_captions,
            "no_items": not rows,
            "ship_ready": bool(
                rows and not bad_format
                and not bad_items
                and not unknown_refs
                and not actionscript
                and not omitted_high
                and not approx_no_note_high
                and not degraded
                and not rt_unknown and not rt_bad
                and not timeline_outside
                and not duplicate_items)}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def flabridge_at(title, items, duration_s,
                 item_id, **kwargs):
    """Item (or kind, direction, or the bridge
    summary) with its rows; unknown id refused."""
    req = flabridge_compile(
        title, items, duration_s, **kwargs)
    wanted = _text(item_id)
    if wanted.lower() == "summary":
        st = req["stats"]
        return {"summary": {
            "format": req["format"],
            "native_format": req["native_format"],
            "items": st["items"],
            "total_count": st["total_count"],
            "supported_pct": st["supported_pct"],
            "approximated_pct":
                st["approximated_pct"],
            "omitted_pct": st["omitted_pct"],
            "actionscript_items":
                st["actionscript_items"],
            "round_trip_degraded":
                st["round_trip_degraded"],
            "ship_ready": st["ship_ready"]},
            "item_count": st["items"],
            "total_count": st["total_count"]}
    for row in req["items"]:
        if row["id"] == wanted:
            return {"item": dict(row),
                    "round_trip": [
                        dict(r) for r
                        in req["round_trip"]
                        if r["id"] == wanted],
                    "kind_rollup": req["stats"]
                    ["kind_rollup"].get(
                        row["kind"], {})}
    if wanted.lower() in req["stats"]["kind_rollup"]:
        kind = wanted.lower()
        return {"kind": kind,
                "items": [
                    dict(r) for r in req["items"]
                    if r["kind"] == kind],
                "rollup": req["stats"]
                ["kind_rollup"].get(kind, {})}
    if wanted.lower() in req["stats"][
            "direction_rollup"]:
        direction = wanted.lower()
        return {"direction": direction,
                "items": [
                    dict(r) for r in req["items"]
                    if r["direction"] == direction],
                "rollup": req["stats"]
                ["direction_rollup"].get(
                    direction, {})}
    raise ValueError("unknown item %r" % (item_id,))


def flabridge_export_json_text(
        title, items, duration_s, **kwargs):
    """Bridge report export as JSON text, items
    grouped by kind plus every row."""
    req = flabridge_compile(
        title, items, duration_s, **kwargs)
    st = req["stats"]
    grouped = {}
    for kind in st["kind_rollup"]:
        grouped[kind] = [
            dict(r) for r in req["items"]
            if r["kind"] == kind]
    payload = {"title": req["title"],
               "duration_s": req["duration_s"],
               "format": req["format"],
               "native_format": req["native_format"],
               "items": st["items"],
               "total_count": st["total_count"],
               "total_frames": st["total_frames"],
               "supported_pct": st["supported_pct"],
               "approximated_pct":
                   st["approximated_pct"],
               "omitted_pct": st["omitted_pct"],
               "actionscript_items": len(
                   st["actionscript_items"]),
               "round_trip_degraded": len(
                   st["round_trip_degraded"]),
               "ship_ready": st["ship_ready"],
               "sha256": req["sha256"],
               "by_kind": grouped,
               "item_rows": req["items"],
               "round_trip_rows": req["round_trip"]}
    return json.dumps(payload, indent=2,
                      ensure_ascii=False) + "\n"


def flabridge_export_csv_text(
        title, items, duration_s, **kwargs):
    """One row per item as CSV, plus a totals
    row."""
    payload = json.loads(flabridge_export_json_text(
        title, items, duration_s, **kwargs))
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(["item", "label", "kind",
                     "direction", "status",
                     "severity", "count", "frames",
                     "note"])
    for row in payload["item_rows"]:
        writer.writerow(
            [row["id"], row["label"], row["kind"],
             row["direction"], row["status"],
             row["severity"], row["count"],
             row["frames"], row["note"]])
    writer.writerow(
        ["total", payload["format"],
         payload["native_format"], payload["items"],
         payload["total_count"],
         payload["total_frames"],
         payload["supported_pct"],
         payload["approximated_pct"],
         payload["omitted_pct"]])
    return buffer.getvalue()


def flabridge_chapters_text(
        title, items, duration_s, **kwargs):
    """Compatibility report markdown grouped by
    kind: one heading per kind, one line per
    item naming its status and note."""
    req = flabridge_compile(
        title, items, duration_s, **kwargs)
    st = req["stats"]
    out_rows = ["# flabridge compatibility %s %s"
                % (req["title"], req["format"])]
    for kind in FLABRIDGE_KINDS:
        if kind not in st["kind_rollup"]:
            continue
        roll = st["kind_rollup"][kind]
        out_rows.append(
            "## %s (%d items, count %d, "
            "supported %.0f%%)"
            % (kind, roll["items"], roll["count"],
               roll["supported_pct"]))
        mine = [r for r in req["items"]
                if r["kind"] == kind]
        for row in mine:
            mark = "x" if row["status"] == \
                "supported" else " "
            out_rows.append(
                "- [%s] %s %s %s %s %s count %d "
                "frames %d note \"%s\""
                % (mark, row["id"], row["label"],
                   row["direction"], row["status"],
                   row["severity"], row["count"],
                   row["frames"], row["note"]))
    out_rows.append(
        "items %d count %d supported %.0f%% "
        "approximated %.0f%% omitted %.0f%% "
        "actionscript %d degraded %d captions %.0f%%"
        % (st["items"], st["total_count"],
           st["supported_pct"],
           st["approximated_pct"], st["omitted_pct"],
           len(st["actionscript_items"]),
           len(st["round_trip_degraded"]),
           100 * st["caption_coverage"]))
    return "\n".join(out_rows) + "\n"


def flabridge_manifest_text(
        title, items, duration_s, **kwargs):
    """Bridge manifest with every item, its
    rollups, and every round-trip row."""
    req = flabridge_compile(
        title, items, duration_s, **kwargs)
    st = req["stats"]
    out_rows = ["# flabridge %s %.3fs %s native %s "
                "%d items count %d supported %.0f%% "
                "approximated %.0f%% omitted %.0f%% "
                "ship %s captions %.0f%% sha %s"
                % (req["title"], req["duration_s"],
                   req["format"],
                   req["native_format"],
                   st["items"], st["total_count"],
                   st["supported_pct"],
                   st["approximated_pct"],
                   st["omitted_pct"],
                   st["ship_ready"],
                   100 * st["caption_coverage"],
                   req["sha256"][:16])]
    for kind in sorted(st["kind_rollup"]):
        roll = st["kind_rollup"][kind]
        out_rows.append(
            "kind %s items %d count %d frames %d "
            "supported %.0f%% approximated %.0f%% "
            "omitted %.0f%%"
            % (kind, roll["items"], roll["count"],
               roll["frames"], roll["supported_pct"],
               roll["approximated_pct"],
               roll["omitted_pct"]))
    for direction in sorted(st["direction_rollup"]):
        roll = st["direction_rollup"][direction]
        out_rows.append(
            "direction %s items %d count %d "
            "supported %.0f%% approximated %.0f%% "
            "omitted %.0f%%"
            % (direction, roll["items"],
               roll["count"], roll["supported_pct"],
               roll["approximated_pct"],
               roll["omitted_pct"]))
    for row in req["items"]:
        out_rows.append(
            "item %s %s %s %s %s %s count %d "
            "frames %d ref %s note \"%s\""
            % (row["id"], row["label"], row["kind"],
               row["direction"], row["status"],
               row["severity"], row["count"],
               row["frames"], row["ref"] or "-",
               row["note"]))
    for row in req["round_trip"]:
        out_rows.append(
            "round-trip %s reimport %s degraded %s"
            % (row["id"], row["status"],
               row["degraded"]))
    out_rows.append(
        "actionscript %s omitted-high %s "
        "approx-no-note %s %s degraded %s "
        "round-trip-missing %s"
        % (st["actionscript_items"] or "none",
           st["omitted_high"] or "none",
           st["approximated_no_note_high"] or "none",
           st["approximated_no_note_rest"] or "none",
           st["round_trip_degraded"] or "none",
           st["round_trip_missing"] or "none"))
    return "\n".join(out_rows) + "\n"


def flabridge_png_bytes(
        title, items, duration_s, **kwargs):
    """Bridge sheet: one block per kind coloured
    by its worst status, item ticks under it
    coloured by status."""
    from PIL import Image, ImageDraw
    req = flabridge_compile(
        title, items, duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 560), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "flabridge %s: %s native %s %d items "
              "count %d ship %s"
              % (req["title"], req["format"],
                 req["native_format"], st["items"],
                 st["total_count"], st["ship_ready"]),
              fill=(240, 240, 245))
    draw.text((30, 44),
              "supported %.0f%% approximated %.0f%% "
              "omitted %.0f%% (count-weighted)"
              % (st["supported_pct"],
                 st["approximated_pct"],
                 st["omitted_pct"]),
              fill=(200, 210, 230))
    palette = {"supported": (53, 165, 140),
               "approximated": (233, 196, 106),
               "omitted": (220, 90, 90)}
    kinds = [k for k in FLABRIDGE_KINDS
             if k in st["kind_rollup"]][:10]
    width = 104.0 if len(kinds) > 8 else 128.0
    x = 30.0
    for kind in kinds:
        roll = st["kind_rollup"][kind]
        if roll["omitted"] or roll["actionscript"]:
            fill = (220, 90, 90)
        elif roll["approximated"]:
            fill = (233, 196, 106)
        else:
            fill = (53, 165, 140)
        draw.rectangle([x, 90, x + width - 8, 250],
                       fill=fill)
        draw.text((x + 6, 104), kind[:15],
                  fill=(24, 24, 32))
        draw.text((x + 6, 128),
                  "items %d" % roll["items"],
                  fill=(24, 24, 32))
        draw.text((x + 6, 152),
                  "count %d" % roll["count"],
                  fill=(24, 24, 32))
        draw.text((x + 6, 176),
                  "sup %.0f%%" % roll["supported_pct"],
                  fill=(24, 24, 32))
        draw.text((x + 6, 200),
                  "frames %d" % roll["frames"],
                  fill=(24, 24, 32))
        ticks = [r for r in req["items"]
                 if r["kind"] == kind]
        for index, row in enumerate(ticks[:4]):
            tx = x + 6 + index * 22
            draw.rectangle(
                [tx, 226, tx + 16, 240],
                fill=palette.get(row["status"],
                                 (24, 24, 32)))
        x += width
    y = 290
    for row in req["items"][:8]:
        draw.text((30, y),
                  "%s %s %s %s %s count %d frames %d"
                  % (row["id"][:12], row["label"][:24],
                     row["kind"][:16],
                     row["direction"], row["status"],
                     row["count"], row["frames"]),
                  fill=(220, 220, 232))
        y += 22
    notes = [
        "actionscript %s omitted-high %s "
        "degraded %s captions %.0f%%"
        % (st["actionscript_items"] or "none",
           st["omitted_high"] or "none",
           st["round_trip_degraded"] or "none",
           100 * st["caption_coverage"]),
        "flabridge sha %s" % req["sha256"][:16]]
    y = 516
    for note in notes:
        draw.text((30, y), note[:96],
                  fill=(180, 240, 200))
        y += 18
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def flabridge_svg_text(
        title, items, duration_s, **kwargs):
    """Item blocks coloured by status as SVG."""
    req = flabridge_compile(
        title, items, duration_s, **kwargs)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="320">',
           '<rect width="1100" height="320" '
           'fill="#181820"/>']
    palette = {"supported": "#35a58c",
               "approximated": "#e9c46a",
               "omitted": "#dc5a5a"}
    x = 50.0
    for row in req["items"][:10]:
        width = 104.0
        fill = palette.get(row["status"], "#888888")
        out.append(
            '<rect id="item-%s" x="%.0f" y="80" '
            'width="%.0f" height="140" fill="%s"/>'
            % (row["id"], x, width - 12, fill))
        out.append(
            '<text x="%.0f" y="244" fill="#f0f0f5" '
            'font-size="12">%s %s</text>'
            % (x + 4, row["id"], row["kind"][:12]))
        out.append(
            '<text x="%.0f" y="262" fill="#a0a0af" '
            'font-size="11">%s count %d</text>'
            % (x + 4, row["status"], row["count"]))
        x += width
    out.append(
        '<text x="30" y="292" fill="#b4f0c8" '
        'font-size="13">flabridge %s: %s, %d items, '
        'supported %.0f%%</text>'
        % (req["title"], req["format"],
           req["stats"]["items"],
           req["stats"]["supported_pct"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _compile_kwargs(d):
    return {"format": d.get("format", "fla"),
            "native_format": d.get(
                "native_format", ".ltoon"),
            "round_trip": d.get("round_trip"),
            "captions": d.get("captions")}


# (stat key, code, severity, message template,
#  hint, guarantee) — message % stat value, or
# % (a, b, ...) when the key is a tuple of keys.
# Error rules first in declared order, with the
# computed messages (format, timeline, caption
# coverage) slotted where the gate has always
# emitted them.
_FINDING_RULES = (
    ("duplicate_items", "flabridge-duplicate-id",
     "error", "duplicate item %s",
     "one id per interchange item", "items"),
    ("bad_items", "flabridge-bad-input", "error",
     "bad item %s",
     "kinds, directions, statuses, "
     "severities, counts and frames "
     "inside their ranges", "items"),
    (("unknown_refs", "round_trip_unknown",
      "round_trip_bad"),
     "flabridge-unknown-ref", "error",
     "unknown reference/round-trip %s %s %s",
     "reference declared items only", "kinds"),
    ("actionscript_items", "flabridge-actionscript",
     "error",
     "ActionScript present and unsupported: %s",
     "remove or replace ActionScript "
     "before interchange", "kinds"),
    ("omitted_high", "flabridge-omitted-high",
     "error", "omitted high-severity item(s): %s",
     "support or rework high-severity "
     "omissions before shipping",
     "compatibility"),
    ("approximated_no_note_high",
     "flabridge-approximated-no-note", "error",
     "high-severity approximated item(s) "
     "without a note: %s",
     "name the approximation in a note",
     "compatibility"),
    ("round_trip_degraded",
     "flabridge-roundtrip-degraded", "error",
     "round trip degraded silently: %s",
     "export then re-import without "
     "status loss, or declare the loss",
     "roundtrip"),
    ("omitted_rest", "flabridge-omitted",
     "warning", "omitted low/medium item(s) %s",
     "support or accept the omissions",
     "compatibility"),
    ("approximated_no_note_rest",
     "flabridge-approximated-no-note", "warning",
     "approximated item(s) without a note %s",
     "name every approximation in a note",
     "compatibility"),
    ("omitted_no_note", "flabridge-omitted-no-note",
     "warning",
     "omitted item(s) without a note %s",
     "name every omission in a note",
     "compatibility"),
    ("round_trip_missing",
     "flabridge-roundtrip-missing", "warning",
     "exported item(s) unverified by "
     "the round trip %s",
     "re-import every exported item",
     "roundtrip"),
    ("unlabelled", "flabridge-unlabelled",
     "warning", "unlabelled item(s) %s",
     "label every interchange item", "items"),
    ("duplicate_label_text",
     "flabridge-duplicate-label", "warning",
     "label(s) shared: %s",
     "one label per item", "items"),
    ("fast_captions", "flabridge-fast-caption",
     "warning", "caption(s) over 4 words/s: %s",
     "slow captions to reading speed", "exports"),
)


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


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) \
        else None
    if not isinstance(board, dict) \
            or not _text(board.get("name")):
        add("flabridge-board-undeclared", "error",
            "storyboard name not declared",
            "declare board {name}")
    licence = _text(d.get("licence")).lower() \
        if isinstance(d, dict) else ""
    if licence != "contract-only":
        add("flabridge-licence", "error",
            "licence %r is not contract-only "
            "(alvillafm/LibreToon, MIT per GitHub "
            "listing, 27 stars, Rust 2D animation "
            "app v1.0.2; house pattern "
            "contract-only, host outside, no code "
            "or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = flabridge_compile(
            d.get("title"), d.get("items"),
            d.get("duration_s"),
            **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("flabridge-invalid-input", "error",
            str(exc),
            "declare items the compiler can hold",
            "items")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"items": st["items"],
                 "total_count": st["total_count"],
                 "supported_pct": st["supported_pct"],
                 "approximated_pct":
                     st["approximated_pct"],
                 "omitted_pct": st["omitted_pct"],
                 "ship_ready": st["ship_ready"],
                 "sha256": proof["sha256"]}
        if st["no_items"]:
            add("flabridge-empty", "error",
                "no interchange items declared",
                "declare the compatibility items",
                "items")
        if st["bad_format"]:
            add("flabridge-format", "error",
                "declared format/native %s is not "
                "fla or xfl with a native format"
                % (st["bad_format"],),
                "declare format fla or xfl and the "
                "native format",
                "kinds")
        for rule in _FINDING_RULES[:7]:
            _emit_rule(add, st, rule)
        if st["timeline_outside"]:
            add("flabridge-timeline-outside",
                "error",
                "caption outside the %.3fs "
                "piece: %s"
                % (proof["duration_s"],
                   st["timeline_outside"][:8]),
                "keep the captions inside the "
                "duration",
                "exports")
        if st["caption_coverage"] < 0.5:
            add("flabridge-caption-coverage",
                "error",
                "captions cover only %.0f%% of the "
                "timeline"
                % (100 * st["caption_coverage"],),
                "caption at least half the timeline",
                "exports")
        for rule in _FINDING_RULES[7:]:
            _emit_rule(add, st, rule)
        if complete:
            if rendered != proof:
                add("flabridge-rendered-mismatch",
                    "error",
                    "rendered flabridge compile "
                    "differs from flabridge_compile "
                    "output",
                    "ship flabridge_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in FLABRIDGE_STATUSES:
        add("flabridge-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("flabridge-output-failed", "error",
            "flabridge marked failed",
            "recompile the bridge report; do not "
            "ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        'flabridge', raw, accepted,
        errors_first=True)


def _evaluate(d):
    return _gate_evaluate(_raw_findings,
                          _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, 'flabridge',
        ('board', 'licence', 'title', 'items',
         'duration_s'),
        _compile_kwargs)


def flabridge_plan(d):
    """Plan the flabridge gate. ``d`` is
    {"board": {"name"}, "licence":
    "contract-only", "title", "items",
    "duration_s", "format", "native_format",
    "round_trip", "captions",
    "rendered": <flabridge_compile output>,
    "status", "accepted": [...]}.
    Ready needs zero errors AND completeness
    AND verification."""
    return _gate_plan("flabridge",
                      _normalise, _evaluate, d)


def flabridge_check(plan):
    """Validate a :func:`flabridge_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("flabridge", "a",
                       _evaluate,
                       flabridge_coverage, plan)


def flabridge_report(plan):
    """Gate result + per-code counts for one piece."""
    return _gate_report(flabridge_check,
                        flabridge_text, plan)


def flabridge_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("flabridge",
                      flabridge_check, plan)


def flabridge_coverage():
    """The seven flabridge guarantees, all
    enforced, plus honest pipeline coverage: the
    gate compiles the declared bridge report
    itself (items, kinds, directions, statuses,
    count-weighted coverage, round-trip
    degradation, caption coverage); the
    LibreToon host (MIT per listing, contract
    only), FLA/XFL parsing and host file write
    stay outside."""
    return _gate_coverage(
        FLABRIDGE_GUARANTEES,
        [('declared', 'covered',
          'storyboard, contract-only licence'),
         ('items', 'covered',
          'id, label, count, frames, note'),
         ('kinds', 'covered',
          'fla/xfl, native, ActionScript blocks'),
         ('compatibility', 'covered',
          'omissions and approximations named'),
         ('roundtrip', 'covered',
          'silent degradation blocks'),
         ('coverage', 'covered',
          'count-weighted, per kind/direction'),
         ('exports', 'covered',
          'report, captions, sheet, renders')])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title,
    items, duration_s} فيُجمَّع هنا
    (mode: "measure")؛ بلا مخرج تُحكم الحزمة
    كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "flabridge needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("items") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "flabridge needs rendered, or "
                "title+items+duration_s")
        bundle["rendered"] = flabridge_compile(
            bundle["title"], bundle["items"],
            bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = flabridge_report(flabridge_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة جسر FLA/XFL: تقرير توافق تبادل "
        "معلن بين fla أو xfl والصيغة الأصلية "
        "عناصر بأنواع واتجاهات وحالات مدعوم "
        "ومقرّب ومحذوف بوزن العدد، وActionScript "
        "يحظر والمحذوف العالي والمقرّب العالي "
        "بلا ملاحظة يحظران ورحلة العودة لا "
        "تتدهور صامتة، وورقة جسر PNG ومخطط SVG "
        "وتقرير توافق وبيان وتصدير JSON وCSV "
        "قبل الشحن (flabridge fla xfl bridge "
        "compatibility interchange supported "
        "approximated omitted actionscript "
        "round trip count weighted native "
        "storyboard ship auditable)",
        "board{name}, licence, title, items, "
        "duration_s, format?, native_format?, "
        "round_trip?, captions?, rendered? | "
        "title+items+duration_s, accepted?"),
}
