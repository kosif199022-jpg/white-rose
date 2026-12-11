"""بوابة نسج نبضات الاستمرارية (film.beatweave).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``beatweave`` في القلم الحي (run160): مشهد
معلن من 2 إلى 8 نبضات (beats) لكل منها معرف ووسم
ونص مصدر، وفحوص استمرارية موزعة على أقسام
(props/lighting/blocking/wardrobe/sound/camera/
other) لكل فحص نبضة وقسم ومسؤول وحالة
(open/accepted/rejected/done) وخطورة ودليل مقتبس
يجب أن يظهر فعلًا في نص نبضته (مطابقة غير حساسة
لحالة الأحرف ومسافات مُطبَّعة) — تُجمَّع وتُقاس:
نبضة بلا فحص أو دليل غير موجود أو قسم مطلوب بلا
تغطية أو فحص مفتوح عالي الخطورة يحظر، والقسم
غير المغطى والمرفوض والمفتوح المنخفض/المتوسط
وبلا وسم أو مسؤول يحذّر، وتجميعات لكل نبضة وقسم
وتغطية تعليقات مقاسة. نموذج Shotweave مدروس منها
(قائمة Devpost منشورة 2026-11-24، Apache-2.0
حسب القائمة كما دوّن القلم؛ عقد فقط، المضيف
والذكاء الاصطناعي خارجًا) — لا مضيف ولا كود ولا
نص مضمّن، ولا يُدّعى أن توليدًا بالذكاء
الاصطناعي أو كتابة ملفات مضيف شُغّلا.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل؛ بحث beatweave في white_rose لم يجد
شيئًا): ``film.contmem`` يحفظ ذاكرة إنتاج
(مراجع وقواعد وتصحيحات)، و``film.scriptbreak``
يجمّع تفكيك السيناريو؛ لا شيء قبلها نسج فحوص
استمرارية لكل نبضة بالأقسام حيث كل فحص يقتبس
دليلًا يظهر فعلًا في نبضته المصدر.

- :func:`beatweave_compile` تجميع نسج النبضات.
- :func:`beatweave_at` نبضة أو قسم أو خلاصة.
- :func:`beatweave_export_json_text` تصدير JSON.
- :func:`beatweave_export_csv_text` تصدير CSV.
- :func:`beatweave_png_bytes` ورقة نسج PNG.
- :func:`beatweave_svg_text` كتل نبضات SVG.
- :func:`beatweave_chapters_text` قائمة فحص
  markdown مجمعة بالأقسام.
- :func:`beatweave_manifest_text` بيان النسج.
- البوابة ``beatweave_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, beats, checks, duration_s, departments,
  required_departments, captions, rendered,
  status, accepted} بسبع ضمانات. الإعفاءات بكود
  دقيق + سبب.

حد صريح: مضيف Shotweave (Apache-2.0 حسب
القائمة، عقد فقط) وتوليده بالذكاء الاصطناعي
وكتابة ملفات المضيف يبقون خارجًا؛ البوابة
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

CAPABILITY = "film.beatweave"

BEATWEAVE_GUARANTEES = (
    ("declared", "board named and licence "
     "contract-only (Shotweave, Devpost listing "
     "published 2026-11-24, Apache-2.0 per "
     "listing; house pattern contract-only, "
     "host and AI outside, no code or text "
     "copied, and a claimed non-contract "
     "licence blocks)"),
    ("beats", "the scene is 2 to 8 declared "
     "beats, each with id, label and source "
     "text; a beat count outside 2-8, "
     "duplicate beat ids and beats without "
     "any continuity check block, unlabelled "
     "beats warn"),
    ("evidence", "every continuity check "
     "quotes evidence text that actually "
     "appears in its source beat, matched as "
     "a case-insensitive whitespace-normalised "
     "substring; evidence not found in the "
     "beat blocks, so no check floats free "
     "of the scene text"),
    ("departments", "checks belong to a "
     "declared department (props, lighting, "
     "blocking, wardrobe, sound, camera or "
     "other); unknown beats, departments, "
     "statuses and severities block, a "
     "required department with no coverage "
     "blocks, any other uncovered department "
     "warns"),
    ("status", "check status is open, "
     "accepted, rejected or done with an "
     "owner and a severity; duplicate check "
     "ids block, rejected checks and open "
     "low or medium checks warn instead of "
     "hiding, checks without an owner warn"),
    ("ship", "an open high-severity check "
     "blocks shipping; accepted and done "
     "checks are counted, and per-beat and "
     "per-department rollups show exactly "
     "where continuity work still stands"),
    ("exports", "timeline bounds and caption "
     "coverage and reading speed are measured, "
     "captions under half block; the "
     "checklist markdown grouped by "
     "department, sheet, SVG, manifest and "
     "export JSON/CSV are compiled "
     "deterministically and hashed"),
)
BEATWEAVE_STATUSES = ("completed", "failed")
BEATWEAVE_MAX_ITEMS = 65536
BEATWEAVE_MIN_BEATS = 2
BEATWEAVE_MAX_BEATS = 8
BEATWEAVE_DEPARTMENTS = ("props", "lighting",
                         "blocking", "wardrobe",
                         "sound", "camera", "other")
BEATWEAVE_CHECK_STATUSES = ("open", "accepted",
                            "rejected", "done")
BEATWEAVE_STATUS_ALIASES = {
    "open": "open", "todo": "open",
    "accepted": "accepted", "accept": "accepted",
    "rejected": "rejected", "reject": "rejected",
    "done": "done", "complete": "done",
    "completed": "done"}
BEATWEAVE_SEVERITIES = ("low", "medium", "high")
BEATWEAVE_SEVERITY_ALIASES = {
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


def _names(value, default):
    if value is None:
        return list(default)
    out = []
    for item in value:
        name = _text(item).lower()
        if name and name not in out:
            out.append(name)
    return out


def _norm(text):
    return " ".join(_text(text).lower().split())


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
    counts = {status: 0
              for status in BEATWEAVE_CHECK_STATUSES}
    for row in rows_:
        if row["status"] in counts:
            counts[row["status"]] += 1
    return {
        "checks": len(rows_),
        "open": counts["open"],
        "accepted": counts["accepted"],
        "rejected": counts["rejected"],
        "done": counts["done"],
        "open_high": [r["id"] for r in rows_
                      if r["status"] == "open"
                      and r["severity"] == "high"]}


def beatweave_compile(title, beats, checks,
                      duration_s, departments=None,
                      required_departments=None,
                      captions=None):
    """Compile a declared beat continuity weave.

    Structural problems raise; contract
    violations are measured. A beat count
    outside 2-8, unchecked beats, missing
    evidence, unknown references, a required
    department without coverage and open
    high-severity checks block; uncovered
    departments, rejected and open low/medium
    checks warn."""
    if not isinstance(title, str) or not title.strip():
        raise ValueError("beatweave title required")
    duration = _num(duration_s, "duration_s")
    if duration <= 0:
        raise ValueError("duration_s must be positive")
    for name, value in (("beats", beats),
                        ("checks", checks),
                        ("departments", departments),
                        ("required_departments",
                         required_departments),
                        ("captions", captions)):
        if value is not None and (
                not isinstance(value, (list, tuple))
                or len(value) > BEATWEAVE_MAX_ITEMS):
            raise ValueError("%s must be a list" % name)

    dept_names = _names(departments,
                        BEATWEAVE_DEPARTMENTS)
    required = _names(required_departments, ())
    unknown_required = [name for name in required
                        if name not in dept_names]

    beat_rows, bad_beats = [], []
    for item in beats or []:
        if not isinstance(item, dict):
            raise ValueError("beat must be a dict")
        bid = _text(item.get("id"))
        label = _text(item.get("label")
                      or item.get("title"))
        text = _text(item.get("text")
                     or item.get("source"))
        if not bid or not text:
            bad_beats.append(bid or "?")
        beat_rows.append({"id": bid, "label": label,
                          "text": text})
    beat_by_id = {}
    for row in beat_rows:
        if row["id"] and row["id"] not in beat_by_id:
            beat_by_id[row["id"]] = row

    check_rows, bad_checks = [], []
    unknown_beats, unknown_departments = [], []
    evidence_missing = []
    for item in checks or []:
        if not isinstance(item, dict):
            raise ValueError("check must be a dict")
        cid = _text(item.get("id"))
        beat = _text(item.get("beat")
                     or item.get("beat_id"))
        dept = _text(item.get("department")
                     or item.get("dept")).lower()
        owner = _text(item.get("owner")
                      or item.get("assignee"))
        status_raw = _text(item.get("status")).lower()
        status = BEATWEAVE_STATUS_ALIASES.get(
            status_raw, status_raw)
        severity_raw = _text(
            item.get("severity")).lower()
        severity = BEATWEAVE_SEVERITY_ALIASES.get(
            severity_raw, severity_raw)
        evidence = _text(item.get("evidence")
                         or item.get("quote"))
        note = _text(item.get("note")
                     or item.get("label"))
        if beat and beat not in beat_by_id:
            unknown_beats.append(beat)
        if dept and dept not in dept_names:
            unknown_departments.append(dept)
        if not cid or not beat or not dept \
                or status \
                not in BEATWEAVE_CHECK_STATUSES \
                or severity \
                not in BEATWEAVE_SEVERITIES:
            bad_checks.append(cid or "?")
        source = beat_by_id.get(beat)
        found = bool(
            evidence and source is not None
            and _norm(evidence) in _norm(source["text"]))
        if not found:
            evidence_missing.append(cid or "?")
        check_rows.append({
            "id": cid, "beat": beat,
            "department": dept, "owner": owner,
            "status": status, "severity": severity,
            "evidence": evidence, "note": note,
            "evidence_found": found})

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

    beat_rollup = {}
    for row in beat_rows:
        if row["id"] and row["id"] not in beat_rollup:
            mine = [r for r in check_rows
                    if r["beat"] == row["id"]]
            entry = _rollup(mine)
            entry["departments"] = sorted(
                {r["department"] for r in mine
                 if r["department"]})
            beat_rollup[row["id"]] = entry
    department_rollup = {}
    for name in dept_names:
        mine = [r for r in check_rows
                if r["department"] == name]
        entry = _rollup(mine)
        entry["beats"] = sorted(
            {r["beat"] for r in mine if r["beat"]})
        department_rollup[name] = entry

    labels_by_text = {}
    for row in beat_rows:
        if row["label"]:
            labels_by_text.setdefault(
                row["label"].lower(), []).append(
                    row["id"])
    beats_without = [row["id"] for row in beat_rows
                     if row["id"]
                     and not beat_rollup.get(
                         row["id"], {}).get("checks")]
    dept_without = [name for name in dept_names
                    if not department_rollup[name]
                    ["checks"]]
    required_without = [name for name in required
                        if name in dept_without]
    open_high = [r["id"] for r in check_rows
                 if r["status"] == "open"
                 and r["severity"] == "high"]
    open_rest = [r["id"] for r in check_rows
                 if r["status"] == "open"
                 and r["severity"] != "high"]
    rejected = [r["id"] for r in check_rows
                if r["status"] == "rejected"]
    accepted = [r["id"] for r in check_rows
                if r["status"] == "accepted"]
    done = [r["id"] for r in check_rows
            if r["status"] == "done"]
    beat_count_ok = bool(
        BEATWEAVE_MIN_BEATS <= len(beat_rows)
        <= BEATWEAVE_MAX_BEATS)
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "beats": beat_rows,
        "checks": check_rows,
        "departments": dept_names,
        "required_departments": required,
        "captions": caption_rows,
        "stats": {
            "beats": len(beat_rows),
            "checks": len(check_rows),
            "departments": len(dept_names),
            "covered_departments": len(
                dept_names) - len(dept_without),
            "status_mix": _mix(check_rows, "status"),
            "severity_mix": _mix(check_rows,
                                 "severity"),
            "department_mix": _mix(check_rows,
                                   "department"),
            "accepted_checks": len(accepted),
            "done_checks": len(done),
            "open_checks": len(open_high)
            + len(open_rest),
            "rejected_checks": rejected,
            "open_high": open_high,
            "open_rest": open_rest,
            "evidence_missing": evidence_missing,
            "beats_without_checks": beats_without,
            "departments_without_coverage":
                dept_without,
            "required_without_coverage":
                required_without,
            "beat_count_ok": beat_count_ok,
            "beat_rollup": beat_rollup,
            "department_rollup": department_rollup,
            "ship_ready": bool(
                beat_rows and check_rows
                and beat_count_ok
                and not beats_without
                and not evidence_missing
                and not open_high
                and not required_without
                and not unknown_beats
                and not unknown_departments
                and not unknown_required
                and not bad_beats
                and not bad_checks
                and not timeline_outside),
            "unknown_beats": sorted(set(unknown_beats)),
            "unknown_departments": sorted(
                set(unknown_departments)),
            "unknown_required": unknown_required,
            "bad_beats": sorted(set(bad_beats)),
            "bad_checks": sorted(set(bad_checks)),
            "duplicate_beats": _duplicates(
                [r["id"] for r in beat_rows]),
            "duplicate_checks": _duplicates(
                [r["id"] for r in check_rows]),
            "timeline_outside": sorted(
                set(timeline_outside)),
            "unlabelled": [r["id"] for r in beat_rows
                           if not r["label"]],
            "no_owner": [r["id"] for r in check_rows
                         if not r["owner"]],
            "duplicate_label_text": {
                k: v for k, v in sorted(
                    labels_by_text.items())
                if len(v) > 1},
            "caption_coverage": round(
                _union_seconds(cspans, duration)
                / duration, 6),
            "fast_captions": fast_captions,
            "no_beats": not beat_rows,
            "no_checks": not check_rows}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def beatweave_at(title, beats, checks, duration_s,
                 beat_id, **kwargs):
    """Beat (or department, or the weave summary)
    with its checks; unknown id refused."""
    req = beatweave_compile(
        title, beats, checks, duration_s, **kwargs)
    wanted = _text(beat_id)
    if wanted.lower() == "summary":
        st = req["stats"]
        return {"summary": {
            "beats": st["beats"],
            "checks": st["checks"],
            "departments": st["departments"],
            "covered_departments":
                st["covered_departments"],
            "accepted_checks": st["accepted_checks"],
            "done_checks": st["done_checks"],
            "open_high": st["open_high"],
            "evidence_missing":
                st["evidence_missing"],
            "ship_ready": st["ship_ready"]},
            "beat_count": st["beats"],
            "check_count": st["checks"]}
    for row in req["beats"]:
        if row["id"] == wanted:
            return {"beat": dict(row),
                    "checks": [
                        dict(c) for c in req["checks"]
                        if c["beat"] == wanted],
                    "rollup": req["stats"]
                    ["beat_rollup"].get(wanted, {})}
    if wanted.lower() in req["departments"]:
        name = wanted.lower()
        return {"department": name,
                "checks": [
                    dict(c) for c in req["checks"]
                    if c["department"] == name],
                "rollup": req["stats"]
                ["department_rollup"].get(name, {})}
    raise ValueError("unknown beat %r" % (beat_id,))


def beatweave_export_json_text(
        title, beats, checks, duration_s, **kwargs):
    """Beat weave export as JSON text, checklist
    grouped by department plus every row."""
    req = beatweave_compile(
        title, beats, checks, duration_s, **kwargs)
    st = req["stats"]
    checklist = {}
    for name in req["departments"]:
        checklist[name] = [
            dict(c) for c in req["checks"]
            if c["department"] == name]
    payload = {"title": req["title"],
               "duration_s": req["duration_s"],
               "beats": st["beats"],
               "checks": st["checks"],
               "departments": st["departments"],
               "covered_departments":
                   st["covered_departments"],
               "accepted_checks":
                   st["accepted_checks"],
               "done_checks": st["done_checks"],
               "open_high": len(st["open_high"]),
               "evidence_missing": len(
                   st["evidence_missing"]),
               "ship_ready": st["ship_ready"],
               "sha256": req["sha256"],
               "checklist": checklist,
               "beat_rows": req["beats"],
               "check_rows": req["checks"]}
    return json.dumps(payload, indent=2,
                      ensure_ascii=False) + "\n"


def beatweave_export_csv_text(
        title, beats, checks, duration_s, **kwargs):
    """One row per check as CSV, plus a totals
    row."""
    payload = json.loads(beatweave_export_json_text(
        title, beats, checks, duration_s, **kwargs))
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(["check", "beat", "department",
                     "status", "severity", "owner",
                     "evidence_found", "evidence"])
    for row in payload["check_rows"]:
        writer.writerow(
            [row["id"], row["beat"],
             row["department"], row["status"],
             row["severity"], row["owner"],
             row["evidence_found"], row["evidence"]])
    writer.writerow(
        ["total", payload["beats"],
         payload["checks"], payload["departments"],
         payload["covered_departments"],
         payload["accepted_checks"],
         payload["done_checks"],
         payload["ship_ready"]])
    return buffer.getvalue()


def beatweave_chapters_text(
        title, beats, checks, duration_s, **kwargs):
    """Checklist markdown grouped by department:
    one heading per department, one checkbox
    line per check with its evidence quote."""
    req = beatweave_compile(
        title, beats, checks, duration_s, **kwargs)
    st = req["stats"]
    out_rows = ["# beatweave checklist %s"
                % req["title"]]
    for name in req["departments"]:
        roll = st["department_rollup"][name]
        out_rows.append(
            "## %s (%d checks, %d open)"
            % (name, roll["checks"], roll["open"]))
        mine = [c for c in req["checks"]
                if c["department"] == name]
        if not mine:
            out_rows.append("- [ ] no checks declared")
        for row in mine:
            mark = "x" if row["status"] in (
                "done", "accepted") else " "
            out_rows.append(
                "- [%s] %s beat %s %s %s owner %s "
                "evidence \"%s\""
                % (mark, row["id"], row["beat"],
                   row["status"], row["severity"],
                   row["owner"] or "-",
                   row["evidence"]))
    out_rows.append(
        "beats %d checks %d departments %d/%d "
        "accepted %d done %d open-high %d "
        "captions %.0f%%"
        % (st["beats"], st["checks"],
           st["covered_departments"],
           st["departments"], st["accepted_checks"],
           st["done_checks"], len(st["open_high"]),
           100 * st["caption_coverage"]))
    return "\n".join(out_rows) + "\n"


def beatweave_manifest_text(
        title, beats, checks, duration_s, **kwargs):
    """Beat weave manifest with every beat, its
    rollup, and every check with evidence."""
    req = beatweave_compile(
        title, beats, checks, duration_s, **kwargs)
    st = req["stats"]
    out_rows = ["# beatweave %s %.3fs %d beats "
                "%d checks %d/%d departments ship %s "
                "captions %.0f%% sha %s"
                % (req["title"], req["duration_s"],
                   st["beats"], st["checks"],
                   st["covered_departments"],
                   st["departments"], st["ship_ready"],
                   100 * st["caption_coverage"],
                   req["sha256"][:16])]
    for row in req["beats"]:
        roll = st["beat_rollup"].get(row["id"], {})
        out_rows.append(
            "beat %s %s checks %s open %s done %s "
            "departments %s text %s"
            % (row["id"], row["label"],
               roll.get("checks", 0),
               roll.get("open", 0),
               roll.get("done", 0),
               ",".join(roll.get("departments", []))
               or "-",
               row["text"]))
    for row in req["checks"]:
        out_rows.append(
            "check %s beat %s %s %s %s owner %s "
            "evidence-found %s \"%s\""
            % (row["id"], row["beat"],
               row["department"], row["status"],
               row["severity"], row["owner"] or "-",
               row["evidence_found"], row["evidence"]))
    out_rows.append(
        "evidence-missing %s unchecked %s "
        "uncovered %s required-uncovered %s "
        "open-high %s rejected %s"
        % (st["evidence_missing"] or "none",
           st["beats_without_checks"] or "none",
           st["departments_without_coverage"]
           or "none",
           st["required_without_coverage"] or "none",
           st["open_high"] or "none",
           st["rejected_checks"] or "none"))
    return "\n".join(out_rows) + "\n"


def beatweave_png_bytes(
        title, beats, checks, duration_s, **kwargs):
    """Beat weave sheet: one block per beat
    coloured by its rollup, check ticks under
    it coloured by status."""
    from PIL import Image, ImageDraw
    req = beatweave_compile(
        title, beats, checks, duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 560), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "beatweave %s: %d beats %d checks "
              "departments %d/%d ship %s"
              % (req["title"], st["beats"],
                 st["checks"],
                 st["covered_departments"],
                 st["departments"], st["ship_ready"]),
              fill=(240, 240, 245))
    palette = {"done": (53, 165, 140),
               "accepted": (233, 196, 106),
               "open": (220, 90, 90),
               "rejected": (160, 90, 200)}
    ordered = req["beats"][:8]
    width = 128.0 if len(ordered) > 6 else 160.0
    x = 30.0
    for row in ordered:
        roll = st["beat_rollup"].get(row["id"], {})
        if roll.get("open_high"):
            fill = (220, 90, 90)
        elif roll.get("open") or roll.get("rejected"):
            fill = (233, 196, 106)
        else:
            fill = (53, 165, 140)
        draw.rectangle([x, 90, x + width - 8, 250],
                       fill=fill)
        draw.text((x + 6, 104), row["id"][:16],
                  fill=(24, 24, 32))
        draw.text((x + 6, 128), row["label"][:16],
                  fill=(24, 24, 32))
        draw.text((x + 6, 152),
                  "checks %s" % roll.get("checks", 0),
                  fill=(24, 24, 32))
        draw.text((x + 6, 176),
                  "done %s acc %s"
                  % (roll.get("done", 0),
                     roll.get("accepted", 0)),
                  fill=(24, 24, 32))
        draw.text((x + 6, 200),
                  "open %s" % roll.get("open", 0),
                  fill=(24, 24, 32))
        ticks = [c for c in req["checks"]
                 if c["beat"] == row["id"]]
        for index, chk in enumerate(ticks[:6]):
            tx = x + 6 + index * 22
            draw.rectangle(
                [tx, 226, tx + 16, 240],
                fill=palette.get(chk["status"],
                                 (24, 24, 32)))
        x += width
    y = 290
    for row in ordered:
        roll = st["beat_rollup"].get(row["id"], {})
        draw.text((30, y),
                  "%s %s checks %s departments %s"
                  % (row["id"][:18], row["label"][:24],
                     roll.get("checks", 0),
                     ",".join(roll.get(
                         "departments", []))[:40]),
                  fill=(220, 220, 232))
        y += 22
    notes = [
        "evidence-missing %s open-high %s "
        "uncovered %s captions %.0f%%"
        % (st["evidence_missing"] or "none",
           st["open_high"] or "none",
           st["departments_without_coverage"]
           or "none",
           100 * st["caption_coverage"]),
        "beatweave sha %s" % req["sha256"][:16]]
    y = 516
    for note in notes:
        draw.text((30, y), note[:96],
                  fill=(180, 240, 200))
        y += 18
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def beatweave_svg_text(
        title, beats, checks, duration_s, **kwargs):
    """Beat blocks coloured by rollup as SVG."""
    req = beatweave_compile(
        title, beats, checks, duration_s, **kwargs)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="320">',
           '<rect width="1100" height="320" '
           'fill="#181820"/>']
    x = 50.0
    for row in req["beats"][:8]:
        width = 128.0
        roll = req["stats"]["beat_rollup"].get(
            row["id"], {})
        if roll.get("open_high"):
            fill = "#dc5a5a"
        elif roll.get("open") or roll.get("rejected"):
            fill = "#e9c46a"
        else:
            fill = "#35a58c"
        out.append(
            '<rect id="beat-%s" x="%.0f" y="80" '
            'width="%.0f" height="140" fill="%s"/>'
            % (row["id"], x, width - 12, fill))
        out.append(
            '<text x="%.0f" y="244" fill="#f0f0f5" '
            'font-size="12">%s %s</text>'
            % (x + 4, row["id"], row["label"]))
        out.append(
            '<text x="%.0f" y="262" fill="#a0a0af" '
            'font-size="11">checks %s done %s</text>'
            % (x + 4, roll.get("checks", 0),
               roll.get("done", 0)))
        x += width
    out.append(
        '<text x="30" y="292" fill="#b4f0c8" '
        'font-size="13">beatweave %s: %d beats, '
        '%d checks, %d departments</text>'
        % (req["title"], req["stats"]["beats"],
           req["stats"]["checks"],
           req["stats"]["departments"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _compile_kwargs(d):
    return {"departments": d.get("departments"),
            "required_departments":
                d.get("required_departments"),
            "captions": d.get("captions")}


# (stat key, code, severity, message template,
#  hint, guarantee) — message % stat value, or
# % (a, b, ...) when the key is a tuple of keys.
# Error rules first in declared order, with the
# computed messages (beat count, timeline,
# caption coverage, uncovered departments)
# slotted where the gate has always emitted them.
_FINDING_RULES = (
    (("duplicate_beats", "duplicate_checks"),
     "beatweave-duplicate-id", "error",
     "duplicate beat/check %s %s",
     "one id per beat and per check", "beats"),
    (("bad_beats", "bad_checks"),
     "beatweave-bad-input", "error",
     "bad beat/check %s %s",
     "ids, text, departments, statuses "
     "and severities inside their ranges",
     "beats"),
    (("unknown_beats", "unknown_departments",
      "unknown_required"),
     "beatweave-unknown-ref", "error",
     "check/required reference unknown "
     "beat/department %s %s %s",
     "reference declared beats and "
     "departments only", "departments"),
    ("evidence_missing",
     "beatweave-evidence-missing", "error",
     "evidence not found in its beat: %s",
     "quote evidence text that actually "
     "appears in the source beat", "evidence"),
    ("beats_without_checks",
     "beatweave-beat-unchecked", "error",
     "beat(s) without continuity "
     "checks: %s",
     "give every beat at least one "
     "continuity check", "beats"),
    ("required_without_coverage",
     "beatweave-required-department", "error",
     "required department(s) with no "
     "coverage: %s",
     "check every required department",
     "departments"),
    ("open_high", "beatweave-open-high", "error",
     "open high-severity check(s): %s",
     "close or accept high-severity "
     "checks before shipping", "ship"),
    ("rejected_checks", "beatweave-rejected",
     "warning", "rejected check(s) %s",
     "rework or drop rejected checks", "status"),
    ("open_rest", "beatweave-open-checks",
     "warning", "open low/medium check(s) %s",
     "close or accept open checks", "status"),
    ("unlabelled", "beatweave-unlabelled",
     "warning", "unlabelled beat(s) %s",
     "label every beat", "beats"),
    ("no_owner", "beatweave-no-owner", "warning",
     "check(s) without an owner %s",
     "assign an owner to every check", "status"),
    ("duplicate_label_text",
     "beatweave-duplicate-label", "warning",
     "label(s) shared: %s",
     "one label per beat", "beats"),
    ("fast_captions", "beatweave-fast-caption",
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
        add("beatweave-board-undeclared", "error",
            "storyboard name not declared",
            "declare board {name}")
    licence = _text(d.get("licence")).lower() \
        if isinstance(d, dict) else ""
    if licence != "contract-only":
        add("beatweave-licence", "error",
            "licence %r is not contract-only "
            "(Shotweave, Devpost listing published "
            "2026-11-24, Apache-2.0 per listing; "
            "house pattern contract-only, host "
            "and AI outside, no code or text "
            "copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = beatweave_compile(
            d.get("title"), d.get("beats"),
            d.get("checks"), d.get("duration_s"),
            **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("beatweave-invalid-input", "error",
            str(exc),
            "declare beats/checks the compiler "
            "can hold",
            "beats")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"beats": st["beats"],
                 "checks": st["checks"],
                 "departments": st["departments"],
                 "covered_departments":
                     st["covered_departments"],
                 "ship_ready": st["ship_ready"],
                 "sha256": proof["sha256"]}
        if st["no_beats"] or st["no_checks"]:
            add("beatweave-empty", "error",
                "no beats or continuity checks "
                "declared",
                "declare the scene beats and "
                "their continuity checks",
                "beats")
        if not st["beat_count_ok"]:
            add("beatweave-beat-count", "error",
                "scene has %d beats, outside 2-8"
                % st["beats"],
                "declare 2 to 8 scene beats",
                "beats")
        for rule in _FINDING_RULES[:7]:
            _emit_rule(add, st, rule)
        if st["timeline_outside"]:
            add("beatweave-timeline-outside",
                "error",
                "caption outside the %.3fs "
                "piece: %s"
                % (proof["duration_s"],
                   st["timeline_outside"][:8]),
                "keep the captions inside the "
                "duration",
                "exports")
        if st["caption_coverage"] < 0.5:
            add("beatweave-caption-coverage",
                "error",
                "captions cover only %.0f%% of the "
                "timeline"
                % (100 * st["caption_coverage"],),
                "caption at least half the timeline",
                "exports")
        uncovered = [
            name for name in
            st["departments_without_coverage"]
            if name not in
            proof["required_departments"]]
        if uncovered:
            add("beatweave-department-uncovered",
                "warning",
                "department(s) with no coverage %s"
                % (uncovered,),
                "check every declared department",
                "departments")
        for rule in _FINDING_RULES[7:]:
            _emit_rule(add, st, rule)
        if complete:
            if rendered != proof:
                add("beatweave-rendered-mismatch",
                    "error",
                    "rendered beatweave compile "
                    "differs from beatweave_compile "
                    "output",
                    "ship beatweave_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in BEATWEAVE_STATUSES:
        add("beatweave-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("beatweave-output-failed", "error",
            "beatweave marked failed",
            "recompile the beat weave; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        'beatweave', raw, accepted,
        errors_first=True)


def _evaluate(d):
    return _gate_evaluate(_raw_findings,
                          _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, 'beatweave',
        ('board', 'licence', 'title', 'beats',
         'checks', 'duration_s'),
        _compile_kwargs)


def beatweave_plan(d):
    """Plan the beatweave gate. ``d`` is
    {"board": {"name"}, "licence":
    "contract-only", "title", "beats",
    "checks", "duration_s", "departments",
    "required_departments", "captions",
    "rendered": <beatweave_compile output>,
    "status", "accepted": [...]}.
    Ready needs zero errors AND completeness
    AND verification."""
    return _gate_plan("beatweave",
                      _normalise, _evaluate, d)


def beatweave_check(plan):
    """Validate a :func:`beatweave_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("beatweave", "a",
                       _evaluate,
                       beatweave_coverage, plan)


def beatweave_report(plan):
    """Gate result + per-code counts for one piece."""
    return _gate_report(beatweave_check,
                        beatweave_text, plan)


def beatweave_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("beatweave",
                      beatweave_check, plan)


def beatweave_coverage():
    """The seven beatweave guarantees, all
    enforced, plus honest pipeline coverage: the
    gate compiles the declared beat weave itself
    (2-8 beats, evidence quoted from the beat
    text, department coverage, status and
    severity, rollups, checklist export,
    caption coverage); the Shotweave host
    (Apache-2.0 per listing, contract only),
    its AI generation and host file write stay
    outside."""
    return _gate_coverage(
        BEATWEAVE_GUARANTEES,
        [('declared', 'covered',
          'storyboard, contract-only licence'),
         ('beats', 'covered',
          '2-8 beats, every beat checked'),
         ('evidence', 'covered',
          'quote found in the source beat'),
         ('departments', 'covered',
          'coverage, required departments'),
         ('status', 'covered',
          'open/accepted/rejected/done, owner'),
         ('ship', 'covered',
          'open high blocks, rollups counted'),
         ('exports', 'covered',
          'checklist, captions, sheet, renders')])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title,
    beats, checks, duration_s} فيُجمَّع هنا
    (mode: "measure")؛ بلا مخرج تُحكم الحزمة
    كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "beatweave needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("beats") is None \
                or bundle.get("checks") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "beatweave needs rendered, or "
                "title+beats+checks+duration_s")
        bundle["rendered"] = beatweave_compile(
            bundle["title"], bundle["beats"],
            bundle["checks"], bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = beatweave_report(beatweave_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة نسج نبضات الاستمرارية: مشهد معلن "
        "من 2 إلى 8 نبضات بنص مصدر وفحوص "
        "استمرارية بالأقسام لكل فحص مسؤول وحالة "
        "وخطورة ودليل مقتبس يظهر فعلًا في نبضته، "
        "ونبضة بلا فحص أو دليل مفقود أو قسم مطلوب "
        "بلا تغطية أو مفتوح عالي الخطورة يحظر، "
        "وورقة نسج PNG ومخطط SVG وقائمة فحص "
        "وبيان وتصدير JSON وCSV قبل الشحن "
        "(beatweave beat continuity weave checks "
        "departments evidence quote rollup "
        "checklist storyboard ship auditable)",
        "board{name}, licence, title, beats, "
        "checks, duration_s, departments?, "
        "required_departments?, captions?, "
        "rendered? | title+beats+checks+"
        "duration_s, accepted?"),
}
