"""بوابة تقويم أيام التصوير (film.shootcal).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``shootcal`` في القلم الحي (run150): أيام
تصوير معلنة في تقويم (معرّف وعنوان وتاريخ،
ومعالم general_call وlunch وsnack وwrap و
basecamp بصيغة HH:MM أو دقائق)، ومشاهد (معرّف
وعنوان وصفحات ودقائق مقدّرة وتمثيل ويوم أو
boneyard)، وتمثيل بأيام غير متاحة وblackout،
تُجمَّع إلى مجاميع مفتش اليوم (عدد مشاهد وصفحات
ودقائق مقدّرة وطول يوم وفجوة غداء)، وتعارضات
توافر/blackout، ويوم/تمثيل مجهول، وحجز مزدوج،
وترتيب معالم، ومجاميع boneyard، وتغطية تعليقات،
وتصدير جدول سطر-واحد JSON وCSV. نموذج
ChrisTempel/cinesched مدروس منها (GPLv3، قيادة
سجلية فقط كما دوّن القلم؛ نمط البيت يبقي المضيف
خارجًا) — عقد فقط، لا مضيف ولا كود copyleft
مضمّن، ولا يُدّعى أن ملف مضيف كُتب.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل): ``film.stripboard`` لوحة شرائط وDOOD،
و``film.gitboard`` لوحة لقطات ومحاولات؛ لا شيء
قبلها جمّع أيام تقويم بمعالم ورقة نداء وتوافر
تمثيل وblackout وboneyard وتصدير سطر-واحد مع
تغطية تعليقات.

- :func:`shootcal_compile` تجميع التقويم المعلن.
- :func:`shootcal_at` صف مفتش يوم أو boneyard.
- :func:`shootcal_days_json_text` جدول JSON.
- :func:`shootcal_days_csv_text` جدول CSV.
- :func:`shootcal_png_bytes` أعمدة أيام PNG.
- :func:`shootcal_svg_text` كتل الأيام SVG.
- :func:`shootcal_chapters_text` فصول الأيام.
- :func:`shootcal_manifest_text` بيان المجاميع.
- البوابة ``shootcal_plan/check/report/text/
  coverage`` تحكم على الحزمة {calendar, licence,
  title, days, scenes, cast, duration_s, captions,
  max_day_minutes, lunch_after_minutes, rendered,
  status, accepted} بسبع ضمانات. الإعفاءات بكود
  دقيق + سبب.

حد صريح: مضيف ChrisTempel/cinesched (GPLv3،
قيادة سجلية فقط، عقد فقط بنمط البيت) ولوحة
الشرائط/DOOD (محكومة أصلًا) وكتابة ملفات المضيف
يبقون خارجًا؛ البوابة تجمّع وتقيس وتحكم هنا
محليًا.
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

CAPABILITY = "film.shootcal"

SHOOTCAL_GUARANTEES = (
    ("declared", "calendar named and licence "
     "contract-only (ChrisTempel/cinesched, GPLv3, "
     "record-only lead; the house pattern keeps the "
     "host outside, no code copied, and a claimed "
     "non-contract licence blocks)"),
    ("days", "every shoot day declares an id and "
     "label with optional date/offset; duplicate "
     "ids and scenes pointing at unknown days are "
     "measured, never guessed"),
    ("scenes", "every scene declares an id, label, "
     "page count, estimated minutes and cast list, "
     "scheduled on a day or left in the boneyard; "
     "bad pages/minutes are measured"),
    ("cast", "cast members declare unavailable and "
     "blackout days; a scene whose cast member is "
     "unavailable or blacked out that day, unknown "
     "cast and double-booked cast are measured"),
    ("milestones", "call-sheet milestones general "
     "call, lunch, snack, wrap and basecamp are "
     "compiled per day: ordering, lunch gap from "
     "general call and day length wrap minus "
     "general call are measured"),
    ("boneyard", "unscheduled scenes sit in the "
     "boneyard with their pages and estimated "
     "minutes totalled; per-day scene counts, page "
     "totals and estimated time are compiled for "
     "the day inspector and one-line export"),
    ("captioned", "caption coverage and reading "
     "speed are measured; captions under half "
     "block; sheet, SVG, chapters, manifest and "
     "days JSON/CSV are compiled deterministically "
     "and hashed"),
)
SHOOTCAL_STATUSES = ("completed", "failed")
SHOOTCAL_MAX_ITEMS = 65536
SHOOTCAL_MAX_DAY_MINUTES = 840
SHOOTCAL_LUNCH_AFTER_MINUTES = 360
SHOOTCAL_MILESTONES = ("general_call", "lunch",
                       "snack", "wrap", "basecamp")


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


def _check_list(name, value):
    if value is not None and (
            not isinstance(value, (list, tuple))
            or len(value) > SHOOTCAL_MAX_ITEMS):
        raise ValueError("%s must be a list" % name)


def _text(item, key):
    return str(item.get(key) or "").strip()


def _dups(values):
    seen = {}
    for value in values:
        if value:
            seen[value] = seen.get(value, 0) + 1
    return sorted(k for k, v in seen.items() if v > 1)


def _clock(value):
    if value is None:
        return None
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return None
        parts = text.split(":")
        if len(parts) != 2:
            return -1.0
        try:
            hours = int(parts[0])
            minutes = int(parts[1])
        except ValueError:
            return -1.0
        if not (0 <= hours <= 47
                and 0 <= minutes <= 59):
            return -1.0
        return hours * 60.0 + minutes
    try:
        return _num(value, "milestone")
    except ValueError:
        return -1.0


def _fmt(minutes):
    if minutes is None:
        return None
    total = int(round(minutes))
    return "%02d:%02d" % (total // 60, total % 60)


def _ids(value):
    if value is None:
        return []
    if isinstance(value, str):
        return [value.strip()] if value.strip() else []
    if isinstance(value, (list, tuple)):
        return [str(v).strip() for v in value
                if str(v).strip()]
    return [str(value).strip()]


def _day_rows(days, max_day, lunch_after):
    rows, bad = [], []
    order_bad, long_days, late_lunch = [], [], []
    for item in days or []:
        if not isinstance(item, dict):
            raise ValueError("day must be a dict")
        did = _text(item, "id")
        when = item.get("date", item.get("offset"))
        marks = item.get("milestones") or {}
        if not isinstance(marks, dict):
            raise ValueError("milestones must be a dict")
        milestones, bad_mark = {}, False
        for name in SHOOTCAL_MILESTONES:
            value = _clock(marks.get(name,
                                     item.get(name)))
            if value is not None and value < 0:
                bad_mark, value = True, None
            milestones[name] = value
        ordered = [milestones[n] for n in
                   ("general_call", "lunch", "snack",
                    "wrap") if milestones[n] is not None]
        if not (ordered == sorted(ordered)
                and len(set(ordered)) == len(ordered)):
            order_bad.append(did or "?")
        general = milestones["general_call"]
        lunch = milestones["lunch"]
        wrap = milestones["wrap"]
        day_length = (wrap - general
                      if wrap is not None
                      and general is not None else None)
        lunch_gap = (lunch - general
                     if lunch is not None
                     and general is not None else None)
        if day_length is not None and day_length > max_day:
            long_days.append(did or "?")
        if lunch_gap is not None \
                and lunch_gap > lunch_after:
            late_lunch.append(did or "?")
        if not did or bad_mark:
            bad.append(did or "?")
        rows.append({
            "id": did, "label": _text(item, "label"),
            "date": (str(when) if when is not None
                     else None),
            "milestones": {n: _fmt(milestones[n])
                           for n in SHOOTCAL_MILESTONES},
            "milestone_minutes": {
                n: (round(milestones[n], 6)
                    if milestones[n] is not None
                    else None)
                for n in SHOOTCAL_MILESTONES},
            "day_length_minutes": (
                round(day_length, 6)
                if day_length is not None else None),
            "lunch_gap_minutes": (
                round(lunch_gap, 6)
                if lunch_gap is not None else None),
            "scene_ids": [], "scene_count": 0,
            "pages": 0.0, "est_minutes": 0.0,
            "cast_ids": [], "conflicts": []})
    flags = {"bad": bad, "order": order_bad,
             "long": long_days, "late": late_lunch}
    return rows, flags


def _cast_rows(cast):
    rows, bad = [], []
    for item in cast or []:
        if not isinstance(item, dict):
            raise ValueError("cast member must be a dict")
        cid = _text(item, "id")
        if not cid:
            bad.append(cid or "?")
        rows.append({
            "id": cid, "label": _text(item, "label"),
            "unavailable": _ids(item.get("unavailable")),
            "blackout": _ids(item.get(
                "blackout", item.get("blackouts"))),
            "scheduled_days": [], "scene_ids": []})
    return rows, bad


def _by_id(rows):
    out = {}
    for row in rows:
        if row["id"] and row["id"] not in out:
            out[row["id"]] = row
    return out


def _scene_rows(scenes, day_by_id, cast_by_id):
    rows, bad = [], []
    unknown_days, unknown_cast = [], []
    double_booked, conflicts, boneyard = [], [], []
    for item in scenes or []:
        if not isinstance(item, dict):
            raise ValueError("scene must be a dict")
        sid = _text(item, "id")
        pages = _num(item.get("pages", 0), "scene pages")
        est = _num(item.get("est_minutes",
                            item.get("minutes", 0)),
                   "scene est_minutes")
        members = _ids(item.get("cast"))
        day_id = item.get("day", item.get("day_id"))
        day_id = (str(day_id).strip()
                  if day_id is not None
                  and str(day_id).strip() else None)
        if not sid or pages < 0 or est < 0:
            bad.append(sid or "?")
        seen = set()
        for cid in members:
            if cid in seen:
                double_booked.append(
                    "%s:%s" % (sid or "?", cid))
            seen.add(cid)
            if cid not in cast_by_id:
                unknown_cast.append(
                    "%s:%s" % (sid or "?", cid))
        if day_id is not None and day_id not in day_by_id:
            unknown_days.append(
                "%s:%s" % (sid or "?", day_id))
        row = {"id": sid, "label": _text(item, "label"),
               "pages": round(pages, 6),
               "est_minutes": round(est, 6),
               "cast": members, "day": day_id,
               "boneyard": day_id is None}
        rows.append(row)
        if day_id is None:
            boneyard.append(row)
            continue
        day = day_by_id.get(day_id)
        if day is None:
            continue
        day["scene_ids"].append(sid)
        day["pages"] = round(day["pages"] + pages, 6)
        day["est_minutes"] = round(
            day["est_minutes"] + est, 6)
        for cid in members:
            if cid not in day["cast_ids"]:
                day["cast_ids"].append(cid)
            member = cast_by_id.get(cid)
            if member is None:
                continue
            if day_id not in member["scheduled_days"]:
                member["scheduled_days"].append(day_id)
            member["scene_ids"].append(sid)
            if day_id in member["unavailable"] \
                    or day_id in member["blackout"]:
                kind = ("blackout"
                        if day_id in member["blackout"]
                        else "unavailable")
                entry = "%s:%s:%s:%s" % (
                    sid or "?", cid, day_id, kind)
                conflicts.append(entry)
                day["conflicts"].append(entry)
    flags = {"bad": bad, "unknown_days": unknown_days,
             "unknown_cast": unknown_cast,
             "double_booked": double_booked,
             "conflicts": conflicts}
    return rows, boneyard, flags


def _caption_rows(captions, duration):
    rows, spans, fast, outside = [], [], [], []
    for item in captions or []:
        if not isinstance(item, dict):
            raise ValueError("caption must be a dict")
        start = _num(item.get("start_s"),
                     "caption start_s")
        end = _num(item.get("end_s"), "caption end_s")
        if end <= start:
            raise ValueError("caption needs start < end")
        text = _text(item, "text")
        if start < 0 or end > duration + 1e-9:
            outside.append(text[:24] or "?")
        wps = len(text.split()) / (end - start)
        rows.append({"start_s": round(start, 6),
                     "end_s": round(end, 6), "text": text,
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
    return rows, covered, fast, outside


def shootcal_compile(title, days, scenes, cast,
                     duration_s, captions=None,
                     max_day_minutes=
                     SHOOTCAL_MAX_DAY_MINUTES,
                     lunch_after_minutes=
                     SHOOTCAL_LUNCH_AFTER_MINUTES):
    """Compile a declared shoot-calendar contract.

    Structural problems raise; contract violations are
    measured in stats."""
    if not isinstance(title, str) or not title.strip():
        raise ValueError("shootcal title required")
    duration = _num(duration_s, "duration_s")
    if duration <= 0:
        raise ValueError("duration_s must be positive")
    max_day = _num(max_day_minutes, "max_day_minutes")
    if max_day <= 0:
        raise ValueError("max_day_minutes must be positive")
    lunch_after = _num(lunch_after_minutes,
                       "lunch_after_minutes")
    if lunch_after <= 0:
        raise ValueError(
            "lunch_after_minutes must be positive")
    for name, value in (("days", days),
                        ("scenes", scenes),
                        ("cast", cast),
                        ("captions", captions)):
        _check_list(name, value)

    day_rows, day_flags = _day_rows(
        days, max_day, lunch_after)
    day_by_id = _by_id(day_rows)
    cast_rows, bad_cast = _cast_rows(cast)
    cast_by_id = _by_id(cast_rows)
    scene_rows, boneyard, scene_flags = _scene_rows(
        scenes, day_by_id, cast_by_id)
    overfull_days, empty_days = [], []
    for day in day_rows:
        day["scene_count"] = len(day["scene_ids"])
        if not day["scene_ids"]:
            empty_days.append(day["id"] or "?")
        length = day["day_length_minutes"]
        if length is not None \
                and day["est_minutes"] > length:
            overfull_days.append(day["id"] or "?")
    caption_rows, covered, fast, outside = \
        _caption_rows(captions, duration)
    labels = {}
    for row in day_rows + scene_rows + cast_rows:
        if row["label"]:
            labels.setdefault(
                row["label"].lower(), []).append(row["id"])
    scheduled = [r for r in scene_rows
                 if r["day"] in day_by_id]
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "max_day_minutes": round(max_day, 6),
        "lunch_after_minutes": round(lunch_after, 6),
        "days": day_rows,
        "scenes": scene_rows,
        "cast": cast_rows,
        "captions": caption_rows,
        "stats": {
            "days": len(day_rows),
            "scenes": len(scene_rows),
            "cast": len(cast_rows),
            "scheduled_scenes": len(scheduled),
            "boneyard_scenes": [r["id"]
                                for r in boneyard],
            "boneyard_pages": round(sum(
                r["pages"] for r in boneyard), 6),
            "boneyard_est_minutes": round(sum(
                r["est_minutes"] for r in boneyard), 6),
            "total_pages": round(sum(
                r["pages"] for r in scene_rows), 6),
            "scheduled_pages": round(sum(
                r["pages"] for r in scheduled), 6),
            "total_est_minutes": round(sum(
                r["est_minutes"] for r in scene_rows), 6),
            "conflicts": sorted(
                set(scene_flags["conflicts"])),
            "unknown_days": sorted(
                set(scene_flags["unknown_days"])),
            "unknown_cast": sorted(
                set(scene_flags["unknown_cast"])),
            "double_booked": sorted(
                set(scene_flags["double_booked"])),
            "milestone_order": sorted(
                set(day_flags["order"])),
            "long_days": sorted(set(day_flags["long"])),
            "late_lunch": sorted(set(day_flags["late"])),
            "overfull_days": sorted(set(overfull_days)),
            "empty_days": sorted(set(empty_days)),
            "bad_days": sorted(set(day_flags["bad"])),
            "bad_scenes": sorted(set(scene_flags["bad"])),
            "bad_cast": sorted(set(bad_cast)),
            "duplicate_days": _dups(
                [r["id"] for r in day_rows]),
            "duplicate_scenes": _dups(
                [r["id"] for r in scene_rows]),
            "duplicate_cast": _dups(
                [r["id"] for r in cast_rows]),
            "timeline_outside": sorted(set(outside)),
            "unlabelled": [r["id"] for r in
                           day_rows + scene_rows
                           + cast_rows if not r["label"]],
            "duplicate_labels": {
                k: v for k, v in sorted(labels.items())
                if len(v) > 1},
            "caption_coverage": round(
                covered / duration, 6),
            "fast_captions": fast,
            "no_days": not day_rows,
            "no_scenes": not scene_rows}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def shootcal_at(title, days, scenes, cast, duration_s,
                day_id, **kwargs):
    """Day-inspector row for one shoot day (or the
    boneyard); unknown day refused."""
    req = shootcal_compile(title, days, scenes, cast,
                           duration_s, **kwargs)
    wanted = str(day_id or "").strip()
    if wanted.lower() == "boneyard":
        rows = [r for r in req["scenes"] if r["boneyard"]]
        return {"day": "boneyard",
                "scene_ids": [r["id"] for r in rows],
                "scene_count": len(rows),
                "pages": req["stats"]["boneyard_pages"],
                "est_minutes":
                    req["stats"]["boneyard_est_minutes"]}
    for row in req["days"]:
        if row["id"] == wanted:
            return {"day": dict(row)}
    raise ValueError("unknown shoot day %r" % (day_id,))


def shootcal_days_json_text(title, days, scenes, cast,
                            duration_s, **kwargs):
    """One-line schedule export as JSON text."""
    req = shootcal_compile(title, days, scenes, cast,
                           duration_s, **kwargs)
    payload = {"title": req["title"],
               "duration_s": req["duration_s"],
               "days": req["stats"]["days"],
               "scenes": req["stats"]["scenes"],
               "scheduled_scenes":
                   req["stats"]["scheduled_scenes"],
               "boneyard_scenes":
                   req["stats"]["boneyard_scenes"],
               "total_pages": req["stats"]["total_pages"],
               "conflicts": req["stats"]["conflicts"],
               "sha256": req["sha256"],
               "schedule": req["days"],
               "scene_rows": req["scenes"],
               "cast_rows": req["cast"]}
    return json.dumps(payload, indent=2,
                      ensure_ascii=False) + "\n"


def shootcal_days_csv_text(title, days, scenes, cast,
                           duration_s, **kwargs):
    """One-line-per-day schedule rows as CSV text."""
    payload = json.loads(shootcal_days_json_text(
        title, days, scenes, cast, duration_s, **kwargs))
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(["day", "label", "date", "scenes",
                     "pages", "est_minutes",
                     "general_call", "lunch", "snack",
                     "wrap", "basecamp",
                     "day_length_minutes",
                     "lunch_gap_minutes", "cast",
                     "scene_ids"])
    for row in payload["schedule"]:
        marks = row["milestones"]
        writer.writerow(
            [row["id"], row["label"], row["date"] or "",
             row["scene_count"], row["pages"],
             row["est_minutes"],
             marks["general_call"] or "",
             marks["lunch"] or "",
             marks["snack"] or "",
             marks["wrap"] or "",
             marks["basecamp"] or "",
             row["day_length_minutes"]
             if row["day_length_minutes"] is not None
             else "",
             row["lunch_gap_minutes"]
             if row["lunch_gap_minutes"] is not None
             else "",
             " ".join(row["cast_ids"]),
             " ".join(row["scene_ids"])])
    writer.writerow(
        ["boneyard", "unscheduled", "",
         len(payload["boneyard_scenes"]), "", "", "",
         "", "", "", "", "", "", "",
         " ".join(payload["boneyard_scenes"])])
    return buffer.getvalue()


def shootcal_chapters_text(title, days, scenes, cast,
                           duration_s, **kwargs):
    """One chapter line per day + boneyard line."""
    req = shootcal_compile(title, days, scenes, cast,
                           duration_s, **kwargs)
    rows = []
    for row in req["days"]:
        marks = row["milestones"]
        rows.append(
            "day %s %s scenes %d pages %.2f est %.0fm "
            "call %s lunch %s snack %s wrap %s "
            "basecamp %s cast %s %s"
            % (row["id"], row["date"] or "-",
               row["scene_count"], row["pages"],
               row["est_minutes"],
               marks["general_call"] or "-",
               marks["lunch"] or "-",
               marks["snack"] or "-",
               marks["wrap"] or "-",
               marks["basecamp"] or "-",
               ",".join(row["cast_ids"]) or "none",
               row["label"]))
    st = req["stats"]
    rows.append(
        "boneyard %s pages %.2f est %.0fm"
        % (",".join(st["boneyard_scenes"]) or "none",
           st["boneyard_pages"],
           st["boneyard_est_minutes"]))
    rows.append(
        "days %d scenes %d scheduled %d pages %.2f "
        "conflicts %s captions %.0f%%"
        % (st["days"], st["scenes"],
           st["scheduled_scenes"], st["total_pages"],
           st["conflicts"] or "none",
           100 * st["caption_coverage"]))
    return "\n".join(rows) + "\n"


def shootcal_manifest_text(title, days, scenes, cast,
                           duration_s, **kwargs):
    """Shoot-calendar manifest with day totals."""
    req = shootcal_compile(title, days, scenes, cast,
                           duration_s, **kwargs)
    st = req["stats"]
    rows = ["# shootcal %s %.3fs %d days %d scenes "
            "scheduled %d pages %.2f conflicts %d "
            "captions %.0f%% sha %s"
            % (req["title"], req["duration_s"],
               st["days"], st["scenes"],
               st["scheduled_scenes"], st["total_pages"],
               len(st["conflicts"]),
               100 * st["caption_coverage"],
               req["sha256"][:16])]
    for row in req["days"]:
        rows.append(
            "day %s scenes %s pages %.2f est %.0fm "
            "length %s lunch-gap %s %s"
            % (row["id"],
               ",".join(row["scene_ids"]) or "none",
               row["pages"], row["est_minutes"],
               ("%.0fm" % row["day_length_minutes"]
                if row["day_length_minutes"] is not None
                else "-"),
               ("%.0fm" % row["lunch_gap_minutes"]
                if row["lunch_gap_minutes"] is not None
                else "-"),
               row["label"]))
    for row in req["scenes"]:
        rows.append(
            "scene %s day %s pages %.2f est %.0fm "
            "cast %s %s"
            % (row["id"], row["day"] or "boneyard",
               row["pages"], row["est_minutes"],
               ",".join(row["cast"]) or "none",
               row["label"]))
    rows.append(
        "boneyard %s conflicts %s unknown-days %s "
        "unknown-cast %s"
        % (st["boneyard_scenes"] or "none",
           st["conflicts"] or "none",
           st["unknown_days"] or "none",
           st["unknown_cast"] or "none"))
    return "\n".join(rows) + "\n"


def shootcal_png_bytes(title, days, scenes, cast,
                       duration_s, **kwargs):
    """Calendar day columns + milestone timeline."""
    from PIL import Image, ImageDraw
    req = shootcal_compile(title, days, scenes, cast,
                           duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 560), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "shootcal %s: %d days %d scenes "
              "scheduled %d pages %.1f conflicts %d"
              % (req["title"], st["days"], st["scenes"],
                 st["scheduled_scenes"],
                 st["total_pages"], len(st["conflicts"])),
              fill=(240, 240, 245))
    rows = req["days"][:7]
    col_w = 1000 // max(1, len(rows) + 1)
    palette = [(43, 76, 155), (46, 127, 168),
               (53, 165, 140), (127, 176, 105),
               (233, 196, 106), (190, 90, 70),
               (130, 90, 170)]
    peak = max([r["pages"] for r in rows] + [1.0])
    for index, row in enumerate(rows):
        x = 50 + index * col_w
        draw.rectangle([x, 60, x + col_w - 12, 430],
                       outline=(240, 240, 245), width=1)
        bar_h = int(150 * row["pages"] / peak)
        draw.rectangle(
            [x + 8, 300 - bar_h, x + col_w - 20, 300],
            fill=palette[index % len(palette)])
        draw.text((x + 8, 70),
                  "%s %s" % (row["id"],
                             row["date"] or ""),
                  fill=(240, 240, 245))
        draw.text((x + 8, 90), row["label"][:16],
                  fill=(200, 200, 215))
        draw.text((x + 8, 110),
                  "%d scenes %.1f pp"
                  % (row["scene_count"], row["pages"]),
                  fill=(200, 200, 215))
        draw.text((x + 8, 130),
                  "est %.0fm" % row["est_minutes"],
                  fill=(200, 200, 215))
        y = 306
        for name in SHOOTCAL_MILESTONES:
            mark = row["milestones"][name]
            if mark:
                draw.text((x + 8, y),
                          "%s %s" % (name[:4], mark),
                          fill=(160, 160, 175))
                y += 16
    bx = 50 + len(rows) * col_w
    draw.rectangle([bx, 60, bx + col_w - 12, 430],
                   outline=(233, 196, 106), width=1)
    draw.text((bx + 8, 70), "boneyard",
              fill=(233, 196, 106))
    draw.text((bx + 8, 90),
              "%d scenes %.1f pp"
              % (len(st["boneyard_scenes"]),
                 st["boneyard_pages"]),
              fill=(200, 200, 215))
    y = 110
    for sid in st["boneyard_scenes"][:8]:
        draw.text((bx + 8, y), sid,
                  fill=(200, 200, 215))
        y += 16
    notes = [
        "cast %s conflicts %s long %s late-lunch %s "
        "captions %.0f%%"
        % (",".join(r["id"] for r in req["cast"])
           or "none",
           st["conflicts"] or "none",
           st["long_days"] or "none",
           st["late_lunch"] or "none",
           100 * st["caption_coverage"]),
        "shootcal sha %s" % req["sha256"][:16]]
    y = 500
    for note in notes:
        draw.text((30, y), note[:96],
                  fill=(180, 240, 200))
        y += 18
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def shootcal_svg_text(title, days, scenes, cast,
                      duration_s, **kwargs):
    """Calendar day blocks as SVG."""
    req = shootcal_compile(title, days, scenes, cast,
                           duration_s, **kwargs)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="320">',
           '<rect width="1100" height="320" '
           'fill="#181820"/>']
    rows = req["days"][:7]
    col_w = 1000 // max(1, len(rows) + 1)
    peak = max([r["pages"] for r in rows] + [1.0])
    for index, row in enumerate(rows):
        x = 50 + index * col_w
        bar_h = int(140 * row["pages"] / peak)
        out.append(
            '<rect id="day-%s" x="%d" y="%d" '
            'width="%d" height="%d" fill="#2e7fa8"/>'
            % (row["id"], x, 220 - bar_h,
               col_w - 12, bar_h))
        out.append(
            '<text x="%d" y="244" fill="#f0f0f5" '
            'font-size="12">%s %d scenes %.1fpp</text>'
            % (x + 4, row["id"], row["scene_count"],
               row["pages"]))
        out.append(
            '<text x="%d" y="262" fill="#a0a0af" '
            'font-size="11">call %s wrap %s</text>'
            % (x + 4,
               row["milestones"]["general_call"] or "-",
               row["milestones"]["wrap"] or "-"))
    bx = 50 + len(rows) * col_w
    out.append(
        '<rect id="day-boneyard" x="%d" y="80" '
        'width="%d" height="140" fill="#e9c46a"/>'
        % (bx, col_w - 12))
    out.append(
        '<text x="%d" y="244" fill="#f0f0f5" '
        'font-size="12">boneyard %d</text>'
        % (bx + 4,
           len(req["stats"]["boneyard_scenes"])))
    out.append(
        '<text x="30" y="292" fill="#b4f0c8" '
        'font-size="13">shootcal %s: %d days, '
        '%d scenes, scheduled %d, conflicts %d</text>'
        % (req["title"], req["stats"]["days"],
           req["stats"]["scenes"],
           req["stats"]["scheduled_scenes"],
           len(req["stats"]["conflicts"])))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _compile_kwargs(d):
    return {"captions": d.get("captions"),
            "max_day_minutes": d.get(
                "max_day_minutes",
                SHOOTCAL_MAX_DAY_MINUTES),
            "lunch_after_minutes": d.get(
                "lunch_after_minutes",
                SHOOTCAL_LUNCH_AFTER_MINUTES)}


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    calendar = d.get("calendar") if isinstance(d, dict) \
        else None
    if not isinstance(calendar, dict) \
            or not str(calendar.get("name") or "").strip():
        add("shootcal-calendar-undeclared", "error",
            "calendar name not declared",
            "declare calendar {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("shootcal-licence", "error",
            "licence %r is not contract-only "
            "(ChrisTempel/cinesched, GPLv3, "
            "record-only lead; house pattern keeps "
            "the host outside, no code copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = shootcal_compile(
            d.get("title"), d.get("days"),
            d.get("scenes"), d.get("cast"),
            d.get("duration_s"), **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("shootcal-invalid-input", "error",
            str(exc),
            "declare days/scenes/cast the compiler "
            "can hold", "days")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"days": st["days"],
                 "scenes": st["scenes"],
                 "scheduled_scenes":
                     st["scheduled_scenes"],
                 "conflicts": len(st["conflicts"]),
                 "sha256": proof["sha256"]}
        dup = (st["duplicate_days"]
               + st["duplicate_scenes"]
               + st["duplicate_cast"])
        checks = [
            (st["no_days"] or st["no_scenes"],
             "shootcal-empty", "error",
             "no shoot days or no scenes declared",
             "declare days and scenes", "days"),
            (dup, "shootcal-duplicate-id", "error",
             "duplicate id(s) %s" % (dup,),
             "one id per day/scene/cast member", "days"),
            (st["bad_days"] or st["bad_scenes"]
             or st["bad_cast"],
             "shootcal-bad-input", "error",
             "bad day/scene/cast %s %s %s"
             % (st["bad_days"], st["bad_scenes"],
                st["bad_cast"]),
             "ids, pages/minutes >= 0, valid "
             "milestone times", "scenes"),
            (st["unknown_days"], "shootcal-unknown-day",
             "error", "scene(s) on unknown day %s"
             % (st["unknown_days"],),
             "schedule on a declared day or the "
             "boneyard", "days"),
            (st["unknown_cast"], "shootcal-unknown-cast",
             "error", "scene cast not declared %s"
             % (st["unknown_cast"],),
             "declare every cast member", "cast"),
            (st["conflicts"], "shootcal-cast-conflict",
             "error",
             "cast unavailable/blackout conflict(s) "
             "%s" % (st["conflicts"],),
             "move the scene or the blackout", "cast"),
            (st["double_booked"],
             "shootcal-double-booked", "error",
             "cast double-booked in scene(s) %s"
             % (st["double_booked"],),
             "one entry per cast member per scene",
             "cast"),
            (st["milestone_order"],
             "shootcal-milestone-order", "error",
             "milestones out of order on day(s) %s"
             % (st["milestone_order"],),
             "general call < lunch < snack < wrap",
             "milestones"),
            (st["timeline_outside"],
             "shootcal-timeline-outside", "error",
             "caption outside the %.3fs piece: %s"
             % (proof["duration_s"],
                st["timeline_outside"][:8]),
             "keep captions inside the duration",
             "captioned"),
            (st["caption_coverage"] < 0.5,
             "shootcal-caption-coverage", "error",
             "captions cover only %.0f%% of the "
             "timeline"
             % (100 * st["caption_coverage"]),
             "caption at least half the timeline",
             "captioned"),
            (st["unlabelled"], "shootcal-unlabelled",
             "warning", "unlabelled id(s) %s"
             % (st["unlabelled"],),
             "label every day/scene/cast member",
             "days"),
            (st["boneyard_scenes"], "shootcal-boneyard",
             "warning",
             "boneyard scene(s) %s pages %.2f"
             % (st["boneyard_scenes"],
                st["boneyard_pages"]),
             "schedule or cut boneyard scenes",
             "boneyard"),
            (st["long_days"], "shootcal-long-day",
             "warning",
             "day(s) over %.0f minutes %s"
             % (proof["max_day_minutes"],
                st["long_days"]),
             "shorten the day or split scenes",
             "milestones"),
            (st["late_lunch"], "shootcal-late-lunch",
             "warning",
             "lunch over %.0f minutes after "
             "general call on day(s) %s"
             % (proof["lunch_after_minutes"],
                st["late_lunch"]),
             "bring lunch earlier", "milestones"),
            (st["overfull_days"],
             "shootcal-overfull-day", "warning",
             "estimated minutes exceed day length "
             "on day(s) %s" % (st["overfull_days"],),
             "move scenes or extend the day",
             "boneyard"),
            (st["empty_days"], "shootcal-empty-day",
             "warning", "day(s) with no scenes %s"
             % (st["empty_days"],),
             "schedule scenes or drop the day", "days"),
            (st["duplicate_labels"],
             "shootcal-duplicate-label", "warning",
             "label(s) shared: %s"
             % (st["duplicate_labels"],),
             "one label per day/scene/cast member",
             "days"),
            (st["fast_captions"],
             "shootcal-fast-caption", "warning",
             "caption(s) over 4 words/s: %s"
             % (st["fast_captions"],),
             "slow captions to reading speed",
             "captioned"),
        ]
        for flag, code, severity, message, hint, guarantee \
                in checks:
            if flag:
                add(code, severity, message, hint, guarantee)
        if complete:
            if rendered != proof:
                add("shootcal-rendered-mismatch", "error",
                    "rendered shootcal compile "
                    "differs from shootcal_compile "
                    "output",
                    "ship shootcal_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in SHOOTCAL_STATUSES:
        add("shootcal-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("shootcal-output-failed", "error",
            "shootcal marked failed",
            "recompile the calendar; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "shootcal", raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(_raw_findings,
                          _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, "shootcal",
        ("calendar", "licence", "title", "days",
         "scenes", "cast", "duration_s"),
        _compile_kwargs)


def shootcal_plan(d):
    """Plan the shootcal gate. ``d`` is
    {"calendar": {"name"}, "licence": "contract-only",
    "title", "days", "scenes", "cast", "duration_s",
    "captions", "max_day_minutes",
    "lunch_after_minutes", "rendered":
    <shootcal_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    return _gate_plan("shootcal", _normalise,
                      _evaluate, d)


def shootcal_check(plan):
    """Validate a :func:`shootcal_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("shootcal", "a", _evaluate,
                       shootcal_coverage, plan)


def shootcal_report(plan):
    """Gate result + per-code counts for one piece."""
    return _gate_report(shootcal_check,
                        shootcal_text, plan)


def shootcal_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("shootcal",
                      shootcal_check, plan)


def shootcal_coverage():
    """The seven shootcal guarantees, all enforced,
    plus honest pipeline coverage: this module
    compiles the declared calendar itself (day
    inspector totals, cast availability/blackout
    conflicts, call-sheet milestones, boneyard,
    one-line JSON/CSV export, caption coverage);
    the cinesched host (ChrisTempel/cinesched,
    GPLv3, record-only lead, contract only by house
    pattern), stripboard/DOOD (already gated) and
    host file write stay outside."""
    return _gate_coverage(
        SHOOTCAL_GUARANTEES, [
            ("declared", "covered",
             "calendar, contract-only licence"),
            ("days", "covered",
             "ids, dates, unknown days measured"),
            ("scenes", "covered",
             "pages, est minutes, cast lists"),
            ("cast", "covered",
             "unavailable/blackout conflicts"),
            ("milestones", "covered",
             "call/lunch/snack/wrap/basecamp order"),
            ("boneyard", "covered",
             "unscheduled scenes, one-line export"),
            ("captioned", "covered",
             "coverage, reading speed, renders")])


def _handler(payload):
    """حزمة كاملة، أو {calendar, licence, title,
    days, scenes, cast, duration_s} فيُجمَّع هنا
    (mode: "measure")؛ بلا مخرج تُحكم الحزمة كما
    هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("shootcal needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("days") is None \
                or bundle.get("scenes") is None \
                or bundle.get("cast") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "shootcal needs rendered, or "
                "title+days+scenes+cast+duration_s")
        bundle["rendered"] = shootcal_compile(
            bundle["title"], bundle["days"],
            bundle["scenes"], bundle["cast"],
            bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = shootcal_report(shootcal_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة تقويم أيام التصوير: أيام معلنة بمعالم "
        "general_call وlunch وsnack وwrap وbasecamp "
        "ومشاهد بصفحات ودقائق مقدّرة وتمثيل بأيام "
        "غير متاحة وblackout تُجمَّع إلى مجاميع "
        "مفتش اليوم وتعارضات توافر وحجز مزدوج "
        "وترتيب معالم وطول يوم وفجوة غداء وboneyard "
        "بمجاميعه وجدول سطر-واحد JSON وCSV، "
        "والمجهول والمكرر والمتعارض وخارج الخط "
        "يحظرون، وأعمدة أيام PNG ومخطط SVG وفصول "
        "وبيان قبل الشحن (shootcal shoot calendar "
        "days scenes cast milestones general_call "
        "lunch snack wrap basecamp boneyard "
        "blackout unavailable call sheet one-line)",
        "calendar{name}, licence, title, days, "
        "scenes, cast, duration_s, captions?, "
        "max_day_minutes?, lunch_after_minutes?, "
        "rendered? | title+days+scenes+cast+"
        "duration_s, accepted?"),
}
