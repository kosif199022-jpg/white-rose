"""بوابة إطار الكود (film.codeframe).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``codeframe`` في القلم الحي (run162): تقرير
دعم معلن لمشاهد كود أولًا — عناصر مشهد بمعرف ووسم
ونوع (video/image/text/shape/svg/transition/
effect/chart/camera/audio/alpha/dom_only/other)
وسطح preview/export/both وحالة supported/
approximated/omitted وخطورة وعدد وإطارات وملاحظة
ومرجع — تُجمَّع وتُقاس بوزن العدد لا الصف: نسب
مدعوم/مقرّب/محذوف وإطاراتها إجمالًا ولكل نوع
وسطح، وعنصر DOM-only يحظر لأن المُصيِّر الأصلي
لا يعيده، وألفا شفافة تحظر في mp4/gif، وfps
ومقاس الإطار معلنان، وتكافؤ معاينة/تصدير معلن
لا ينحرف صامتًا: حالة مصدّرة أدنى من المعلنة
تحظر والمصدّر الغائب عن التكافؤ يحذّر كغير
موثّق، والمحذوف عالي الخطورة والمقرّب العالي
بلا ملاحظة يحظران، والمحذوف المنخفض/المتوسط
والمقرّب بلا ملاحظة وبلا وسم يحذّرون، وتغطية
تعليقات مقاسة. نموذج celesta-studio/Celesta
مدروس منها (MIT OR Apache-2.0 حسب README،
Apache-2.0 حسب قائمة GitHub، 35 نجمة، أداة
فيديو كود أولًا React/TypeScript بمُصيِّر Rust
أصلي كما دوّن القلم؛ عقد فقط، المضيف خارجًا)
— لا مضيف ولا كود ولا نص مضمّن، ولا يُدّعى أن
المُصيِّر الأصلي أو كتابة ملفات مضيف شُغّلا.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل؛ بحث codeframe وCelesta في white_rose
لم يجد شيئًا): ``film.codeframe`` تقرير توافق
تبادل FLA/XFL، و``film.assetgrid`` يتتبع
إصدارات الأصول ومخرجاتها المنشورة، وتصديرات
SVG والأطلس تجمّع مخرجاتها الخاصة؛ لا شيء
قبلها عقد دعم مشاهد كود أولًا على سطحي
المعاينة والتصدير بوزن العدد مع رفض DOM-only
وتكافؤ لا ينحرف صامتًا.

- :func:`codeframe_compile` تجميع تقرير الدعم.
- :func:`codeframe_at` مشهد أو نوع أو سطح أو خلاصة.
- :func:`codeframe_export_json_text` تصدير JSON.
- :func:`codeframe_export_csv_text` تصدير CSV.
- :func:`codeframe_png_bytes` ورقة مشاهد PNG.
- :func:`codeframe_svg_text` كتل مشاهد SVG.
- :func:`codeframe_chapters_text` تقرير دعم
  markdown مجمع بالأنواع.
- :func:`codeframe_manifest_text` بيان المشاهد.
- البوابة ``codeframe_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, scenes, duration_s, format,
  project_format, parity, captions, fps, width,
  height, alpha, rendered, status, accepted}
  بسبع ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف Celesta (MIT OR Apache-2.0 حسب
README، عقد فقط) ومُصيِّره الأصلي وكتابة ملفات
المضيف يبقون خارجًا؛ البوابة تجمّع وتقيس
وتحكم هنا محليًا.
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

CAPABILITY = "film.codeframe"

CODEFRAME_GUARANTEES = (
    ("declared", "a named board and a "
     "contract-only licence declaration "
     "(celesta-studio/Celesta, MIT OR "
     "Apache-2.0 per README, Apache-2.0 per "
     "GitHub listing, 35 stars, code-first "
     "React/TypeScript video tool with a "
     "project Rust renderer; the house pattern "
     "keeps the host outside, nothing copied, "
     "and claiming another licence blocks)"),
    ("scenes", "each code-first scene element "
     "carries id, label, kind, a preview/"
     "export/both surface, a supported/"
     "approximated/omitted status, count and "
     "frames affected, a note and a severity; "
     "duplicated ids and malformed scenes "
     "block, scenes without a label warn"),
    ("kinds", "kinds run video, image, text, "
     "shape, svg, transition, effect, chart, "
     "camera, audio, alpha, dom_only and "
     "other, against a declared mp4/mov/webm/"
     "gif/png export format plus the project "
     "format; unknown kinds, surfaces, "
     "statuses, severities, formats and "
     "references block, any DOM-only element "
     "blocks as unreproducible by a project "
     "renderer, and transparent alpha blocks "
     "in mp4 and gif"),
    ("support", "omissions and approximations "
     "are named, never hidden: an omitted "
     "high-severity scene blocks, a "
     "high-severity approximation without a "
     "note blocks while lower ones warn, and "
     "omitted low or medium scenes warn"),
    ("parity", "preview and export must agree "
     "frame by frame: an exported status "
     "ranked below the declared one blocks as "
     "silent drift, unknown parity ids block, "
     "and exported scenes absent from the "
     "parity check warn as unverified"),
    ("coverage", "coverage weighs scene count "
     "rather than rows: supported, "
     "approximated and omitted percentages "
     "with frames affected, overall and "
     "rolled up per kind and per surface, "
     "with fps, width, height, alpha and the "
     "expected frame count declared, so a "
     "heavy omission cannot hide behind light "
     "supported rows"),
    ("exports", "timeline bounds, caption "
     "coverage and reading speed are "
     "measured and captions under half "
     "block; the support report by kind, "
     "sheet, SVG, manifest and export "
     "JSON/CSV compile deterministically "
     "and are hashed"),
)
CODEFRAME_STATUSES = ("completed", "failed")
CODEFRAME_MAX_SCENES = 65536
CODEFRAME_FORMATS = ("mp4", "mov",
                     "webm", "gif", "png")
CODEFRAME_ALPHA_FORMATS = ("mov", "webm",
                           "png")
CODEFRAME_KINDS = ("video", "image", "text",
                   "shape", "svg",
                   "transition", "effect",
                   "chart", "camera", "audio",
                   "alpha", "dom_only", "other")
CODEFRAME_SURFACES = ("preview", "export",
                      "both")
CODEFRAME_SCENE_STATUSES = ("supported",
                           "approximated", "omitted")
CODEFRAME_STATUS_RANK = {"omitted": 0,
                         "approximated": 1,
                         "supported": 2}
CODEFRAME_SEVERITIES = ("low", "medium", "high")
CODEFRAME_SEVERITY_ALIASES = {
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
    entry = {"scenes": len(rows_), "count": total,
             "frames": sum(r["frames"]
                           for r in rows_)}
    for status in CODEFRAME_SCENE_STATUSES:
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
    entry["dom_only"] = [
        r["id"] for r in rows_
        if r["kind"] == "dom_only"]
    return entry


def codeframe_compile(title, scenes, duration_s,
                      format="mp4",
                      project_format="react-ts",
                      parity=None,
                      captions=None, fps=30,
                      width=1080, height=1920,
                      alpha=False):
    """Compile a declared code-first scene
    report.

    Structural problems raise; contract
    violations are measured. DOM-only
    scenes, omitted high-severity scenes,
    high-severity approximations without a
    note, silent parity drift, duplicates
    and unknown references block; omitted
    low/medium scenes, lower-severity
    approximations without a note,
    unverified parity scenes and unlabelled
    scenes warn."""
    if not isinstance(title, str) or not title.strip():
        raise ValueError("codeframe title required")
    duration = _num(duration_s, "duration_s")
    if duration <= 0:
        raise ValueError("duration_s must be positive")
    for name, value in (("scenes", scenes),
                        ("parity", parity),
                        ("captions", captions)):
        if value is not None and (
                not isinstance(value, (list, tuple))
                or len(value) > CODEFRAME_MAX_SCENES):
            raise ValueError("%s must be a list" % name)
    fmt = _text(format).lower()
    project = _text(project_format)
    bad_format = [] if fmt in CODEFRAME_FORMATS \
        else [fmt or "?"]
    if not project:
        bad_format.append("project:?")
    fps_n = _num(fps, "fps")
    width_n = _num(width, "width")
    height_n = _num(height, "height")
    if fps_n < 1 or fps_n > 240 \
            or fps_n != int(fps_n):
        bad_format.append("fps:%s" % (fps,))
    if width_n < 16 or width_n > 16384 \
            or width_n != int(width_n):
        bad_format.append("width:%s" % (width,))
    if height_n < 16 or height_n > 16384 \
            or height_n != int(height_n):
        bad_format.append("height:%s" % (height,))
    alpha_flag = bool(alpha)
    if alpha_flag and fmt in CODEFRAME_FORMATS \
            and fmt not in CODEFRAME_ALPHA_FORMATS:
        bad_format.append("alpha:" + fmt)

    rows, bad_scenes = [], []
    for scene in scenes or []:
        if not isinstance(scene, dict):
            raise ValueError("scene must be a dict")
        iid = _text(scene.get("id"))
        label = _text(scene.get("label")
                      or scene.get("title"))
        kind = _text(scene.get("kind")).lower() \
            .replace("-", "_").replace(" ", "_")
        surface = _text(
            scene.get("surface")).lower()
        status = _text(scene.get("status")).lower()
        severity_raw = _text(
            scene.get("severity")).lower()
        severity = CODEFRAME_SEVERITY_ALIASES.get(
            severity_raw, severity_raw)
        note = _text(scene.get("note")
                     or scene.get("evidence"))
        ref = _text(scene.get("ref")
                    or scene.get("parent")
                    or scene.get("symbol_ref"))
        count = _num(scene.get("count", 1),
                     "scene count")
        frames = _num(scene.get("frames", 0),
                      "scene frames")
        if not iid \
                or kind not in CODEFRAME_KINDS \
                or surface \
                not in CODEFRAME_SURFACES \
                or status \
                not in CODEFRAME_SCENE_STATUSES \
                or severity \
                not in CODEFRAME_SEVERITIES \
                or count < 1 or count != int(count) \
                or frames < 0 \
                or frames != int(frames):
            bad_scenes.append(iid or "?")
        rows.append({
            "id": iid, "label": label, "kind": kind,
            "surface": surface, "status": status,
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
    for scene in parity or []:
        if not isinstance(scene, dict):
            raise ValueError(
                "parity entry must be a dict")
        rid = _text(scene.get("id"))
        rstatus = _text(
            scene.get("status")
            or scene.get("export_status")).lower()
        if rid not in by_id:
            rt_unknown.append(rid or "?")
        if rstatus not in CODEFRAME_SCENE_STATUSES:
            rt_bad.append(rid or "?")
        source = by_id.get(rid)
        is_degraded = bool(
            source is not None
            and rstatus in CODEFRAME_STATUS_RANK
            and source["status"]
            in CODEFRAME_STATUS_RANK
            and CODEFRAME_STATUS_RANK[rstatus]
            < CODEFRAME_STATUS_RANK[source["status"]])
        if is_degraded:
            degraded.append(rid)
        rt_rows.append({"id": rid, "status": rstatus,
                        "degraded": is_degraded})
    rt_ids = {r["id"] for r in rt_rows}
    rt_missing = []
    if parity is not None:
        rt_missing = [r["id"] for r in rows
                      if r["surface"] in (
                          "export", "both")
                      and r["id"]
                      and r["id"] not in rt_ids]

    caption_rows, cspans, fast_captions = [], [], []
    timeline_outside = []
    for scene in captions or []:
        if not isinstance(scene, dict):
            raise ValueError("caption must be a dict")
        start = _num(scene.get("start_s"),
                     "caption start_s")
        end = _num(scene.get("end_s"), "caption end_s")
        if end <= start:
            raise ValueError("caption needs start < end")
        text = _text(scene.get("text"))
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
    for kind in CODEFRAME_KINDS:
        mine = [r for r in rows if r["kind"] == kind]
        if mine:
            kind_rollup[kind] = _rollup(mine)
    surface_rollup = {}
    for surface in CODEFRAME_SURFACES:
        mine = [r for r in rows
                if r["surface"] == surface]
        if mine:
            surface_rollup[surface] = \
                _rollup(mine)
    overall = _rollup(rows)
    labels_by_text = {}
    for row in rows:
        if row["label"]:
            labels_by_text.setdefault(
                row["label"].lower(), []).append(
                    row["id"])
    dom_only = overall["dom_only"]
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
    duplicate_scenes = _duplicates(
        [r["id"] for r in rows])
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "format": fmt,
        "project_format": project,
        "fps": int(fps_n),
        "width": int(width_n),
        "height": int(height_n),
        "alpha": alpha_flag,
        "scenes": rows,
        "parity": rt_rows,
        "captions": caption_rows,
        "stats": {
            "scenes": len(rows),
            "total_count": overall["count"],
            "total_frames": overall["frames"],
            "kinds": len(kind_rollup),
            "supported_scenes": overall["supported"],
            "approximated_scenes":
                overall["approximated"],
            "omitted_scenes": overall["omitted"],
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
            "surface_mix": _mix(rows, "surface"),
            "severity_mix": _mix(rows, "severity"),
            "kind_rollup": kind_rollup,
            "surface_rollup": surface_rollup,
            "dom_only_scenes": dom_only,
            "omitted_high": omitted_high,
            "omitted_rest": omitted_rest,
            "approximated_no_note_high":
                approx_no_note_high,
            "approximated_no_note_rest":
                approx_no_note_rest,
            "omitted_no_note": omitted_no_note,
            "parity_degraded": degraded,
            "parity_missing": rt_missing,
            "parity_unknown": sorted(
                set(rt_unknown)),
            "parity_bad": sorted(set(rt_bad)),
            "bad_format": bad_format,
            "unknown_refs": unknown_refs,
            "bad_scenes": sorted(set(bad_scenes)),
            "duplicate_scenes": duplicate_scenes,
            "timeline_outside": sorted(
                set(timeline_outside)),
            "unlabelled": [r["id"] for r in rows
                           if not r["label"]],
            "duplicate_label_text": {
                k: v for k, v in sorted(
                    labels_by_text.items())
                if len(v) > 1},
            "fps": int(fps_n),
            "width": int(width_n),
            "height": int(height_n),
            "alpha": alpha_flag,
            "expected_frames": int(round(
                duration * fps_n)),
            "caption_coverage": round(
                _union_seconds(cspans, duration)
                / duration, 6),
            "fast_captions": fast_captions,
            "no_scenes": not rows,
            "ship_ready": bool(
                rows and not bad_format
                and not bad_scenes
                and not unknown_refs
                and not dom_only
                and not omitted_high
                and not approx_no_note_high
                and not degraded
                and not rt_unknown and not rt_bad
                and not timeline_outside
                and not duplicate_scenes)}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def codeframe_at(title, scenes, duration_s,
                 scene_id, **kwargs):
    """Scene (or kind, surface, or the scene
    summary) with its rows; unknown id refused."""
    req = codeframe_compile(
        title, scenes, duration_s, **kwargs)
    wanted = _text(scene_id)
    if wanted.lower() == "summary":
        st = req["stats"]
        return {"summary": {
            "format": req["format"],
            "project_format": req["project_format"],
            "scenes": st["scenes"],
            "total_count": st["total_count"],
            "supported_pct": st["supported_pct"],
            "approximated_pct":
                st["approximated_pct"],
            "omitted_pct": st["omitted_pct"],
            "dom_only_scenes":
                st["dom_only_scenes"],
            "parity_degraded":
                st["parity_degraded"],
            "ship_ready": st["ship_ready"]},
            "scene_count": st["scenes"],
            "total_count": st["total_count"]}
    for row in req["scenes"]:
        if row["id"] == wanted:
            return {"scene": dict(row),
                    "parity": [
                        dict(r) for r
                        in req["parity"]
                        if r["id"] == wanted],
                    "kind_rollup": req["stats"]
                    ["kind_rollup"].get(
                        row["kind"], {})}
    if wanted.lower() in req["stats"]["kind_rollup"]:
        kind = wanted.lower()
        return {"kind": kind,
                "scenes": [
                    dict(r) for r in req["scenes"]
                    if r["kind"] == kind],
                "rollup": req["stats"]
                ["kind_rollup"].get(kind, {})}
    if wanted.lower() in req["stats"][
            "surface_rollup"]:
        surface = wanted.lower()
        return {"surface": surface,
                "scenes": [
                    dict(r) for r in req["scenes"]
                    if r["surface"] == surface],
                "rollup": req["stats"]
                ["surface_rollup"].get(
                    surface, {})}
    raise ValueError("unknown scene %r" % (scene_id,))


def codeframe_export_json_text(
        title, scenes, duration_s, **kwargs):
    """Scene report export as JSON text, scenes
    grouped by kind plus every row."""
    req = codeframe_compile(
        title, scenes, duration_s, **kwargs)
    st = req["stats"]
    grouped = {}
    for kind in st["kind_rollup"]:
        grouped[kind] = [
            dict(r) for r in req["scenes"]
            if r["kind"] == kind]
    payload = {"title": req["title"],
               "duration_s": req["duration_s"],
               "format": req["format"],
               "project_format": req["project_format"],
               "scenes": st["scenes"],
               "total_count": st["total_count"],
               "total_frames": st["total_frames"],
               "supported_pct": st["supported_pct"],
               "approximated_pct":
                   st["approximated_pct"],
               "omitted_pct": st["omitted_pct"],
               "dom_only_scenes": len(
                   st["dom_only_scenes"]),
               "parity_degraded": len(
                   st["parity_degraded"]),
               "ship_ready": st["ship_ready"],
               "sha256": req["sha256"],
               "by_kind": grouped,
               "scene_rows": req["scenes"],
               "parity_rows": req["parity"]}
    return json.dumps(payload, indent=2,
                      ensure_ascii=False) + "\n"


def codeframe_export_csv_text(
        title, scenes, duration_s, **kwargs):
    """One row per scene as CSV, plus a totals
    row."""
    payload = json.loads(codeframe_export_json_text(
        title, scenes, duration_s, **kwargs))
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(["scene", "label", "kind",
                     "surface", "status",
                     "severity", "count", "frames",
                     "note"])
    for row in payload["scene_rows"]:
        writer.writerow(
            [row["id"], row["label"], row["kind"],
             row["surface"], row["status"],
             row["severity"], row["count"],
             row["frames"], row["note"]])
    writer.writerow(
        ["total", payload["format"],
         payload["project_format"], payload["scenes"],
         payload["total_count"],
         payload["total_frames"],
         payload["supported_pct"],
         payload["approximated_pct"],
         payload["omitted_pct"]])
    return buffer.getvalue()


def codeframe_chapters_text(
        title, scenes, duration_s, **kwargs):
    """Support report markdown grouped by
    kind: one heading per kind, one line per
    scene naming its status and note."""
    req = codeframe_compile(
        title, scenes, duration_s, **kwargs)
    st = req["stats"]
    out_rows = ["# codeframe support %s %s"
                % (req["title"], req["format"])]
    for kind in CODEFRAME_KINDS:
        if kind not in st["kind_rollup"]:
            continue
        roll = st["kind_rollup"][kind]
        out_rows.append(
            "## %s (%d scenes, count %d, "
            "supported %.0f%%)"
            % (kind, roll["scenes"], roll["count"],
               roll["supported_pct"]))
        mine = [r for r in req["scenes"]
                if r["kind"] == kind]
        for row in mine:
            mark = "x" if row["status"] == \
                "supported" else " "
            out_rows.append(
                "- [%s] %s %s %s %s %s count %d "
                "frames %d note \"%s\""
                % (mark, row["id"], row["label"],
                   row["surface"], row["status"],
                   row["severity"], row["count"],
                   row["frames"], row["note"]))
    out_rows.append(
        "scenes %d count %d supported %.0f%% "
        "approximated %.0f%% omitted %.0f%% "
        "dom_only %d degraded %d captions %.0f%%"
        % (st["scenes"], st["total_count"],
           st["supported_pct"],
           st["approximated_pct"], st["omitted_pct"],
           len(st["dom_only_scenes"]),
           len(st["parity_degraded"]),
           100 * st["caption_coverage"]))
    return "\n".join(out_rows) + "\n"


def codeframe_manifest_text(
        title, scenes, duration_s, **kwargs):
    """Scene manifest with every scene, its
    rollups, and every parity row."""
    req = codeframe_compile(
        title, scenes, duration_s, **kwargs)
    st = req["stats"]
    out_rows = ["# codeframe %s %.3fs %s project %s "
                "%d scenes count %d supported %.0f%% "
                "approximated %.0f%% omitted %.0f%% "
                "ship %s captions %.0f%% sha %s"
                % (req["title"], req["duration_s"],
                   req["format"],
                   req["project_format"],
                   st["scenes"], st["total_count"],
                   st["supported_pct"],
                   st["approximated_pct"],
                   st["omitted_pct"],
                   st["ship_ready"],
                   100 * st["caption_coverage"],
                   req["sha256"][:16])]
    for kind in sorted(st["kind_rollup"]):
        roll = st["kind_rollup"][kind]
        out_rows.append(
            "kind %s scenes %d count %d frames %d "
            "supported %.0f%% approximated %.0f%% "
            "omitted %.0f%%"
            % (kind, roll["scenes"], roll["count"],
               roll["frames"], roll["supported_pct"],
               roll["approximated_pct"],
               roll["omitted_pct"]))
    for surface in sorted(st["surface_rollup"]):
        roll = st["surface_rollup"][surface]
        out_rows.append(
            "surface %s scenes %d count %d "
            "supported %.0f%% approximated %.0f%% "
            "omitted %.0f%%"
            % (surface, roll["scenes"],
               roll["count"], roll["supported_pct"],
               roll["approximated_pct"],
               roll["omitted_pct"]))
    for row in req["scenes"]:
        out_rows.append(
            "scene %s %s %s %s %s %s count %d "
            "frames %d ref %s note \"%s\""
            % (row["id"], row["label"], row["kind"],
               row["surface"], row["status"],
               row["severity"], row["count"],
               row["frames"], row["ref"] or "-",
               row["note"]))
    for row in req["parity"]:
        out_rows.append(
            "parity %s export %s degraded %s"
            % (row["id"], row["status"],
               row["degraded"]))
    out_rows.append(
        "dom_only %s omitted-high %s "
        "approx-no-note %s %s degraded %s "
        "parity-missing %s"
        % (st["dom_only_scenes"] or "none",
           st["omitted_high"] or "none",
           st["approximated_no_note_high"] or "none",
           st["approximated_no_note_rest"] or "none",
           st["parity_degraded"] or "none",
           st["parity_missing"] or "none"))
    return "\n".join(out_rows) + "\n"


def codeframe_png_bytes(
        title, scenes, duration_s, **kwargs):
    """Scene sheet: one block per kind coloured
    by its worst status, scene ticks under it
    coloured by status."""
    from PIL import Image, ImageDraw
    req = codeframe_compile(
        title, scenes, duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 560), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "codeframe %s: %s project %s %d scenes "
              "count %d ship %s"
              % (req["title"], req["format"],
                 req["project_format"], st["scenes"],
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
    kinds = [k for k in CODEFRAME_KINDS
             if k in st["kind_rollup"]][:10]
    width = 104.0 if len(kinds) > 8 else 128.0
    x = 30.0
    for kind in kinds:
        roll = st["kind_rollup"][kind]
        if roll["omitted"] or roll["dom_only"]:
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
                  "scenes %d" % roll["scenes"],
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
        ticks = [r for r in req["scenes"]
                 if r["kind"] == kind]
        for index, row in enumerate(ticks[:4]):
            tx = x + 6 + index * 22
            draw.rectangle(
                [tx, 226, tx + 16, 240],
                fill=palette.get(row["status"],
                                 (24, 24, 32)))
        x += width
    y = 290
    for row in req["scenes"][:8]:
        draw.text((30, y),
                  "%s %s %s %s %s count %d frames %d"
                  % (row["id"][:12], row["label"][:24],
                     row["kind"][:16],
                     row["surface"], row["status"],
                     row["count"], row["frames"]),
                  fill=(220, 220, 232))
        y += 22
    notes = [
        "dom_only %s omitted-high %s "
        "degraded %s captions %.0f%%"
        % (st["dom_only_scenes"] or "none",
           st["omitted_high"] or "none",
           st["parity_degraded"] or "none",
           100 * st["caption_coverage"]),
        "codeframe sha %s" % req["sha256"][:16]]
    y = 516
    for note in notes:
        draw.text((30, y), note[:96],
                  fill=(180, 240, 200))
        y += 18
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def codeframe_svg_text(
        title, scenes, duration_s, **kwargs):
    """Scene blocks coloured by status as SVG."""
    req = codeframe_compile(
        title, scenes, duration_s, **kwargs)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="320">',
           '<rect width="1100" height="320" '
           'fill="#181820"/>']
    palette = {"supported": "#35a58c",
               "approximated": "#e9c46a",
               "omitted": "#dc5a5a"}
    x = 50.0
    for row in req["scenes"][:10]:
        width = 104.0
        fill = palette.get(row["status"], "#888888")
        out.append(
            '<rect id="scene-%s" x="%.0f" y="80" '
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
        'font-size="13">codeframe %s: %s, %d scenes, '
        'supported %.0f%%</text>'
        % (req["title"], req["format"],
           req["stats"]["scenes"],
           req["stats"]["supported_pct"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _compile_kwargs(d):
    return {"format": d.get("format", "mp4"),
            "project_format": d.get(
                "project_format", "react-ts"),
            "parity": d.get("parity"),
            "captions": d.get("captions"),
            "fps": d.get("fps", 30),
            "width": d.get("width", 1080),
            "height": d.get("height", 1920),
            "alpha": d.get("alpha", False)}


# (stat key, code, severity, message template,
#  hint, guarantee) — message % stat value, or
# % (a, b, ...) when the key is a tuple of keys.
# Error rules first in declared order, with the
# computed messages (format, timeline, caption
# coverage) slotted where the gate has always
# emitted them.
_FINDING_RULES = (
    ("duplicate_scenes", "codeframe-duplicate-id",
     "error", "duplicate scene %s",
     "one id per code-first scene", "scenes"),
    ("bad_scenes", "codeframe-bad-input", "error",
     "bad scene %s",
     "kinds, surfaces, statuses, "
     "severities, counts and frames "
     "inside their ranges", "scenes"),
    (("unknown_refs", "parity_unknown",
      "parity_bad"),
     "codeframe-unknown-ref", "error",
     "unknown reference/parity %s %s %s",
     "reference declared scenes only", "kinds"),
    ("dom_only_scenes", "codeframe-dom-only",
     "error",
     "DOM-only present and unsupported: %s",
     "replace DOM-only elements with "
     "renderer-native ones", "kinds"),
    ("omitted_high", "codeframe-omitted-high",
     "error", "omitted high-severity scene(s): %s",
     "support or rework high-severity "
     "omissions before shipping",
     "support"),
    ("approximated_no_note_high",
     "codeframe-approximated-no-note", "error",
     "high-severity approximated scene(s) "
     "without a note: %s",
     "name the approximation in a note",
     "support"),
    ("parity_degraded",
     "codeframe-parity-degraded", "error",
     "parity degraded silently: %s",
     "export then re-import without "
     "status loss, or declare the loss",
     "parity"),
    ("omitted_rest", "codeframe-omitted",
     "warning", "omitted low/medium scene(s) %s",
     "support or accept the omissions",
     "support"),
    ("approximated_no_note_rest",
     "codeframe-approximated-no-note", "warning",
     "approximated scene(s) without a note %s",
     "name every approximation in a note",
     "support"),
    ("omitted_no_note", "codeframe-omitted-no-note",
     "warning",
     "omitted scene(s) without a note %s",
     "name every omission in a note",
     "support"),
    ("parity_missing",
     "codeframe-parity-missing", "warning",
     "exported scene(s) unverified by "
     "the parity %s",
     "re-import every exported scene",
     "parity"),
    ("unlabelled", "codeframe-unlabelled",
     "warning", "unlabelled scene(s) %s",
     "label every scene element", "scenes"),
    ("duplicate_label_text",
     "codeframe-duplicate-label", "warning",
     "label(s) shared: %s",
     "one label per scene", "scenes"),
    ("fast_captions", "codeframe-fast-caption",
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
        add("codeframe-board-undeclared", "error",
            "storyboard name not declared",
            "declare board {name}")
    licence = _text(d.get("licence")).lower() \
        if isinstance(d, dict) else ""
    if licence != "contract-only":
        add("codeframe-licence", "error",
            "licence %r is not contract-only "
            "(celesta-studio/Celesta, MIT OR "
            "Apache-2.0 per README, Apache-2.0 "
            "per GitHub listing, 35 stars, "
            "code-first video tool; house "
            "pattern contract-only, host "
            "outside, no code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = codeframe_compile(
            d.get("title"), d.get("scenes"),
            d.get("duration_s"),
            **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("codeframe-invalid-input", "error",
            str(exc),
            "declare scenes the compiler can hold",
            "scenes")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"scenes": st["scenes"],
                 "total_count": st["total_count"],
                 "supported_pct": st["supported_pct"],
                 "approximated_pct":
                     st["approximated_pct"],
                 "omitted_pct": st["omitted_pct"],
                 "ship_ready": st["ship_ready"],
                 "sha256": proof["sha256"]}
        if st["no_scenes"]:
            add("codeframe-empty", "error",
                "no code-first scenes declared",
                "declare the scene elements",
                "scenes")
        if st["bad_format"]:
            add("codeframe-format", "error",
                "declared format/project/fps/size/"
                "alpha %s is not mp4/mov/webm/gif/"
                "png with a project format, sane "
                "fps and frame size, and alpha "
                "only where the format carries it"
                % (st["bad_format"],),
                "declare an export format, the "
                "project format, fps, width, "
                "height and alpha honestly",
                "kinds")
        for rule in _FINDING_RULES[:7]:
            _emit_rule(add, st, rule)
        if st["timeline_outside"]:
            add("codeframe-timeline-outside",
                "error",
                "caption outside the %.3fs "
                "piece: %s"
                % (proof["duration_s"],
                   st["timeline_outside"][:8]),
                "keep the captions inside the "
                "duration",
                "exports")
        if st["caption_coverage"] < 0.5:
            add("codeframe-caption-coverage",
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
                add("codeframe-rendered-mismatch",
                    "error",
                    "rendered codeframe compile "
                    "differs from codeframe_compile "
                    "output",
                    "ship codeframe_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in CODEFRAME_STATUSES:
        add("codeframe-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("codeframe-output-failed", "error",
            "codeframe marked failed",
            "recompile the scene report; do not "
            "ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        'codeframe', raw, accepted,
        errors_first=True)


def _evaluate(d):
    return _gate_evaluate(_raw_findings,
                          _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, 'codeframe',
        ('board', 'licence', 'title', 'scenes',
         'duration_s'),
        _compile_kwargs)


def codeframe_plan(d):
    """Plan the codeframe gate. ``d`` is
    {"board": {"name"}, "licence":
    "contract-only", "title", "scenes",
    "duration_s", "format", "project_format",
    "parity", "captions", "fps", "width",
    "height", "alpha",
    "rendered": <codeframe_compile output>,
    "status", "accepted": [...]}.
    Ready needs zero errors AND completeness
    AND verification."""
    return _gate_plan("codeframe",
                      _normalise, _evaluate, d)


def codeframe_check(plan):
    """Validate a :func:`codeframe_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("codeframe", "a",
                       _evaluate,
                       codeframe_coverage, plan)


def codeframe_report(plan):
    """Gate result + per-code counts for one piece."""
    return _gate_report(codeframe_check,
                        codeframe_text, plan)


def codeframe_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("codeframe",
                      codeframe_check, plan)


def codeframe_coverage():
    """The seven codeframe guarantees, all
    enforced, plus honest pipeline coverage: the
    gate compiles the declared code-first
    scene report itself (scenes, kinds,
    surfaces, statuses, count-weighted
    coverage, preview/export parity drift,
    fps/size/alpha, caption coverage); the
    Celesta host (MIT OR Apache-2.0 per
    README, contract only), its native
    renderer and host file write stay
    outside."""
    return _gate_coverage(
        CODEFRAME_GUARANTEES,
        [('declared', 'covered',
          'storyboard, contract-only licence'),
         ('scenes', 'covered',
          'id, label, count, frames, note'),
         ('kinds', 'covered',
          'formats, alpha, DOM-only blocks'),
         ('support', 'covered',
          'omissions and approximations named'),
         ('parity', 'covered',
          'silent preview/export drift blocks'),
         ('coverage', 'covered',
          'count-weighted, per kind/surface'),
         ('exports', 'covered',
          'report, captions, sheet, renders')])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title,
    scenes, duration_s} فيُجمَّع هنا
    (mode: "measure")؛ بلا مخرج تُحكم الحزمة
    كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "codeframe needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("scenes") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "codeframe needs rendered, or "
                "title+scenes+duration_s")
        bundle["rendered"] = codeframe_compile(
            bundle["title"], bundle["scenes"],
            bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = codeframe_report(codeframe_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة إطار الكود: تقرير دعم معلن "
        "لمشاهد كود أولًا عناصر بأنواع وأسطح "
        "معاينة وتصدير وحالات مدعوم ومقرّب "
        "ومحذوف بوزن العدد، وDOM-only يحظر "
        "والألفا في mp4 تحظر والمحذوف العالي "
        "والمقرّب العالي بلا ملاحظة يحظران "
        "وتكافؤ المعاينة والتصدير لا ينحرف "
        "صامتًا، وورقة مشاهد PNG ومخطط SVG "
        "وتقرير دعم وبيان وتصدير JSON وCSV "
        "قبل الشحن (codeframe code first scene "
        "preview export parity supported "
        "approximated omitted dom only alpha "
        "fps count weighted project storyboard "
        "ship auditable)",
        "board{name}, licence, title, scenes, "
        "duration_s, format?, project_format?, "
        "parity?, captions?, fps?, width?, "
        "height?, alpha?, rendered? | "
        "title+scenes+duration_s, accepted?"),
}
