"""بوابة لوحة الشرائط (film.stripboard).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``stripboard`` في القلم الحي (run143):
مشاهد معلنة بموقع وداخلي/خارجي ونهاري/ليلي
وصفحات بالأثمان وعناصر تمثيل وساعات تقديرية،
وأيام تصوير بسعة وساعة بدء، وشرائط مرتّبة
تُسند كل مشهد مرة واحدة بالضبط، تُجمَّع إلى
صفحات وساعات مقابل السعة وحركات شركة ووقت
انعطاف (turnaround) وجدول يوم-خارج-أيام
(day-out-of-days) للتمثيل قابل للتصدير JSON
وCSV، وتغطية تعليقات. نموذج Method Schedule
مدروس منها (Method Schedule/methodschedule
رخصة غير موثقة كما دوّن القلم؛ المضيف نفسه
غير مضمّن) — عقد فقط، لا مضيف ولا كود منسوخ،
ولا يُدّعى أن برنامج جدولة حقيقي نُفّذ.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل): بوابات الستوري بورد وقائمة اللقطات
ترتّب لقطات داخل مشهد، و``film.shot_board``
يخطط لقطات؛ لا شيء قبلها جمّع مشاهد معلنة
وأيام تصوير وشرائط مرتّبة إلى صفحات وساعات
مقابل سعة وحركات شركة وانعطاف وجدول
يوم-خارج-أيام للتمثيل.

- :func:`stripboard_compile` تجميع الجدول.
- :func:`stripboard_at` يوم تصوير واحد.
- :func:`stripboard_dod_json_text` جدول JSON.
- :func:`stripboard_dod_csv_text` جدول CSV.
- :func:`stripboard_png_bytes` ورقة لوحة PNG.
- :func:`stripboard_svg_text` مخطط لوحة SVG.
- :func:`stripboard_chapters_text` فصول الأيام.
- :func:`stripboard_manifest_text` بيان التجميع.
- البوابة ``stripboard_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, scenes, days, strips, duration_s, fps,
  cast, captions, rendered, status, accepted}
  بسبع ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف Method Schedule (رخصة غير
موثقة، عقد فقط) وإرسال أوراق الاستدعاء وكتابة
ملفات المضيف يبقون خارجًا؛ البوابة تجمّع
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

CAPABILITY = "film.stripboard"

STRIPBOARD_GUARANTEES = (
    ("declared", "board named and licence contract-only "
     "(Method Schedule/methodschedule licence "
     "unverified; host stays outside, no code copied)"),
    ("scenes", "every scene declares an id, location, "
     "INT/EXT, DAY/NIGHT, pages in eighths, cast "
     "elements and estimated hours; strips name only "
     "declared scenes, never guessed scenes"),
    ("days", "every shooting day declares an id, "
     "capacity hours and a start hour; strips name "
     "only declared days and order by sequence"),
    ("strips", "the ordered strip assignment places "
     "each scene exactly once; unscheduled and "
     "double-scheduled scenes are measured, and "
     "location/company moves count per day and "
     "across the whole schedule"),
    ("turnaround", "per-day pages, estimated hours vs "
     "capacity and wrap are measured; over-capacity "
     "blocks and turnaround under twelve hours "
     "between consecutive days blocks"),
    ("dod", "cast day-out-of-days derives first and "
     "last work day, work days, hold/idle days "
     "between and total span, exported as JSON text "
     "and CSV text"),
    ("captioned", "caption coverage and reading speed "
     "are measured; captions under half block; sheet, "
     "SVG, chapters and manifest are compiled "
     "deterministically and hashed"),
)
STRIPBOARD_STATUSES = ("completed", "failed")
STRIPBOARD_MAX_ITEMS = 65536
STRIPBOARD_TURNAROUND_MIN = 12.0
STRIPBOARD_TIGHT_WARN = 0.92
STRIPBOARD_NIGHT_WARN = 0.5
STRIPBOARD_HOLD_WARN = 1
STRIPBOARD_MOVE_WARN = 3

_PALETTE_RGB = [(242, 194, 48), (120, 220, 160),
                (240, 130, 160), (130, 180, 250)]
_PALETTE_HEX = ["#f2c230", "#78dca0", "#f082a0",
                "#82b4fa"]


def _num(value, what):
    """A finite JSON number as float; bool/str refuse."""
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
            or len(value) > STRIPBOARD_MAX_ITEMS):
        raise ValueError("%s must be a list" % name)


def _duplicates(rows):
    seen = {}
    for row in rows:
        seen[row["id"]] = seen.get(row["id"], 0) + 1
    return sorted(k for k, v in seen.items() if v > 1)


def _by_id(rows):
    out = {}
    for row in rows:
        out.setdefault(row["id"], row)
    return out


def _text(item, key):
    return str(item.get(key) or "").strip()


def _cast_rows(cast, scene_rows):
    """Declared cast, or derived from scenes if None."""
    if cast is None:
        derived = sorted({c for r in scene_rows
                          for c in r["cast"] if c})
        return [{"id": c, "label": c} for c in derived], []
    rows, bad = [], []
    for item in cast:
        if not isinstance(item, dict):
            raise ValueError("cast element must be a dict")
        cid, label = _text(item, "id"), _text(item, "label")
        if not cid:
            bad.append(cid or "?")
        rows.append({"id": cid, "label": label})
    return rows, bad


def _scene_rows(scenes, cast_ids):
    rows, bad, unknown_cast = [], [], []
    for item in scenes or []:
        if not isinstance(item, dict):
            raise ValueError("scene must be a dict")
        sid = _text(item, "id")
        location = _text(item, "location")
        int_ext = _text(item, "int_ext").upper()
        day_night = _text(item, "day_night").upper()
        eighths = _num(item.get("pages_eighths"),
                       "scene pages_eighths")
        hours = _num(item.get("est_hours"),
                     "scene est_hours")
        raw_cast = item.get("cast") or []
        if not isinstance(raw_cast, (list, tuple)):
            raise ValueError("scene cast must be a list")
        members = [str(c or "").strip() for c in raw_cast]
        if not sid or not location \
                or int_ext not in ("INT", "EXT") \
                or day_night not in ("DAY", "NIGHT") \
                or eighths <= 0 \
                or eighths != int(eighths) \
                or hours <= 0 \
                or any(not c for c in members):
            bad.append(sid or "?")
        if cast_ids is not None:
            unknown_cast.extend(
                "%s:%s" % (sid or "?", m) for m in members
                if m and m not in cast_ids)
        rows.append({
            "id": sid, "label": _text(item, "label"),
            "location": location, "int_ext": int_ext,
            "day_night": day_night,
            "pages_eighths": int(eighths)
            if eighths == int(eighths)
            else round(eighths, 6),
            "pages": round(eighths / 8.0, 6),
            "cast": members,
            "est_hours": round(hours, 6)})
    return rows, bad, unknown_cast


def _day_rows(days):
    rows, bad = [], []
    for index, item in enumerate(days or []):
        if not isinstance(item, dict):
            raise ValueError("day must be a dict")
        did = _text(item, "id")
        capacity = _num(item.get("capacity_hours"),
                        "day capacity_hours")
        start = _num(item.get("start_hour", 7.0),
                     "day start_hour")
        if not did or capacity <= 0 \
                or not (0.0 <= start < 24.0):
            bad.append(did or "?")
        rows.append({
            "id": did, "label": _text(item, "label"),
            "index": index,
            "capacity_hours": round(capacity, 6),
            "start_hour": round(start, 6)})
    return rows, bad


def _strip_rows(strips, scenes_by_id, days_by_id):
    rows, bad = [], []
    unknown_scenes, unknown_days = [], []
    for item in strips or []:
        if not isinstance(item, dict):
            raise ValueError("strip must be a dict")
        scene, day = _text(item, "scene"), _text(item, "day")
        sequence = _num(item.get("sequence"),
                        "strip sequence")
        if not scene or not day or sequence <= 0 \
                or sequence != int(sequence):
            bad.append("%s:%s" % (scene or "?", day or "?"))
        if scene not in scenes_by_id:
            unknown_scenes.append(scene or "?")
        if day not in days_by_id:
            unknown_days.append(day or "?")
        rows.append({
            "scene": scene, "day": day,
            "sequence": int(sequence)
            if sequence == int(sequence)
            else round(sequence, 6)})
    seen = {}
    for row in rows:
        key = (row["day"], row["sequence"])
        seen[key] = seen.get(key, 0) + 1
    bad.extend("%s#%s" % key for key, count
               in sorted(seen.items()) if count > 1)
    return rows, bad, unknown_scenes, unknown_days


def _caption_rows(captions, duration):
    rows, spans, fast, outside = [], [], [], []
    for item in captions or []:
        if not isinstance(item, dict):
            raise ValueError("caption must be a dict")
        start = _num(item.get("start_s"), "caption start_s")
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
        spans.append((max(0.0, start), min(duration, end)))
        if wps > 4.0:
            fast.append(text[:24])
    covered, current = 0.0, None
    for start, end in sorted(spans):
        if end <= start:
            continue
        if current is None or start > current[1]:
            if current is not None:
                covered += current[1] - current[0]
            current = [start, end]
        else:
            current[1] = max(current[1], end)
    if current is not None:
        covered += current[1] - current[0]
    return rows, covered, fast, outside


def stripboard_compile(title, scenes, days, strips,
                       duration_s, fps=24, cast=None,
                       captions=None):
    """Compile a declared stripboard contract.

    Structural problems raise; contract violations
    (bad/unknown/duplicate ids, unscheduled or
    double-scheduled scenes, over-capacity days,
    short turnaround, caption gaps) are measured
    in stats for the gate to judge."""
    if not isinstance(title, str) or not title.strip():
        raise ValueError("stripboard title required")
    duration = _num(duration_s, "duration_s")
    if duration <= 0:
        raise ValueError("duration_s must be positive")
    fps_value = _num(fps, "fps")
    if fps_value != int(fps_value) \
            or not (1 <= fps_value <= 120):
        raise ValueError("fps must be an integer 1..120")
    fps_value = int(fps_value)
    for name, value in (("scenes", scenes),
                        ("days", days),
                        ("strips", strips),
                        ("cast", cast),
                        ("captions", captions)):
        _check_list(name, value)

    declared_ids = None
    if cast is not None:
        probe, _ = _cast_rows(cast, [])
        declared_ids = {r["id"] for r in probe}
    scene_rows, bad_scenes, unknown_cast = _scene_rows(
        scenes, declared_ids)
    cast_rows, bad_cast = _cast_rows(cast, scene_rows)
    scenes_by_id = _by_id(scene_rows)
    day_rows, bad_days = _day_rows(days)
    days_by_id = _by_id(day_rows)
    strip_rows, bad_strips, unknown_scenes, \
        unknown_days = _strip_rows(
            strips, scenes_by_id, days_by_id)

    scheduled = {}
    for row in strip_rows:
        if row["scene"] in scenes_by_id \
                and row["day"] in days_by_id:
            scheduled.setdefault(row["scene"], []).append(row)
    double_scheduled = sorted(
        k for k, v in scheduled.items() if len(v) > 1)
    unscheduled = sorted(
        r["id"] for r in scene_rows
        if r["id"] and r["id"] not in scheduled)

    ordered = []
    over_capacity, tight_capacity, empty_days = [], [], []
    company_move_heavy, night_heavy = [], []
    total_moves = 0
    prev_location = None
    for day in day_rows:
        day_strips = sorted(
            (r for r in strip_rows
             if r["day"] == day["id"]
             and r["scene"] in scenes_by_id),
            key=lambda r: (r["sequence"], r["scene"]))
        day_scenes = [scenes_by_id[r["scene"]]
                      for r in day_strips]
        moves = sum(
            1 for a, b in zip(day_scenes, day_scenes[1:])
            if a["location"] != b["location"])
        cross_move = 1 if day_scenes \
            and prev_location is not None \
            and day_scenes[0]["location"] != prev_location \
            else 0
        if day_scenes:
            prev_location = day_scenes[-1]["location"]
        total_moves += moves + cross_move
        eighths = sum(s["pages_eighths"] for s in day_scenes
                      if isinstance(s["pages_eighths"], int))
        hours = sum(s["est_hours"] for s in day_scenes)
        capacity = day["capacity_hours"]
        over = max(0.0, hours - capacity) \
            if capacity > 0 else hours
        utilisation = hours / capacity if capacity > 0 else 0.0
        night = sum(1 for s in day_scenes
                    if s["day_night"] == "NIGHT")
        day.update({
            "scenes": [s["id"] for s in day_scenes],
            "strips": [{"scene": r["scene"],
                        "sequence": r["sequence"]}
                       for r in day_strips],
            "pages_eighths": eighths,
            "pages": round(eighths / 8.0, 6),
            "est_hours": round(hours, 6),
            "remaining_hours": round(capacity - hours, 6),
            "over_hours": round(over, 6),
            "utilisation": round(utilisation, 6),
            "moves": moves, "cross_day_move": cross_move,
            "locations": sorted({s["location"]
                                 for s in day_scenes}),
            "day_scenes": len(day_scenes) - night,
            "night_scenes": night,
            "int_scenes": sum(
                1 for s in day_scenes
                if s["int_ext"] == "INT"),
            "ext_scenes": sum(
                1 for s in day_scenes
                if s["int_ext"] == "EXT"),
            "cast": sorted({c for s in day_scenes
                            for c in s["cast"]}),
            "wrap_hour": round(day["start_hour"] + hours, 6)})
        ordered.extend(day_scenes)
        if over > 1e-9:
            over_capacity.append(day["id"] or "?")
        elif utilisation >= STRIPBOARD_TIGHT_WARN \
                and day_scenes:
            tight_capacity.append(day["id"] or "?")
        if not day_scenes:
            empty_days.append(day["id"] or "?")
        if moves + cross_move >= STRIPBOARD_MOVE_WARN:
            company_move_heavy.append(day["id"] or "?")
        if night >= 2 and night / len(day_scenes) \
                > STRIPBOARD_NIGHT_WARN:
            night_heavy.append(day["id"] or "?")

    turnarounds, turnaround_short = [], []
    for prev, cur in zip(day_rows, day_rows[1:]):
        gap = (24.0 + cur["start_hour"]) - prev["wrap_hour"]
        turnarounds.append({
            "from_day": prev["id"], "to_day": cur["id"],
            "hours": round(gap, 6)})
        if gap < STRIPBOARD_TURNAROUND_MIN - 1e-9:
            turnaround_short.append(
                "%s->%s" % (prev["id"] or "?",
                            cur["id"] or "?"))
    min_turnaround = min((t["hours"] for t in turnarounds),
                         default=None)

    dod_rows, long_hold, unused = [], [], []
    for member in cast_rows:
        work = [day["index"] for day in day_rows
                if member["id"] in day["cast"]]
        if work:
            first, last = min(work), max(work)
            span = last - first + 1
            hold = span - len(work)
            first_id = day_rows[first]["id"]
            last_id = day_rows[last]["id"]
        else:
            first = last = None
            span = hold = 0
            first_id = last_id = None
            unused.append(member["id"] or "?")
        if hold >= STRIPBOARD_HOLD_WARN:
            long_hold.append(member["id"] or "?")
        dod_rows.append({
            "id": member["id"], "label": member["label"],
            "first_day": first_id, "last_day": last_id,
            "first_index": first, "last_index": last,
            "work_days": len(work),
            "work_day_ids": [day_rows[i]["id"] for i in work],
            "hold_days": hold, "span_days": span,
            "scenes": sum(
                1 for s in ordered
                if member["id"] in s["cast"])})

    for row in scene_rows:
        hits = scheduled.get(row["id"]) or []
        row["scheduled_day"] = hits[0]["day"] if hits else None
        row["sequence"] = hits[0]["sequence"] if hits else None

    caption_rows, cap_covered, fast_captions, \
        timeline_outside = _caption_rows(captions, duration)

    labels = {}
    for row in scene_rows + day_rows + cast_rows:
        if row["label"]:
            labels.setdefault(
                row["label"].lower(), []).append(row["id"])
    total_eighths = sum(
        r["pages_eighths"] for r in scene_rows
        if isinstance(r["pages_eighths"], int))
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "fps": fps_value,
        "scenes": scene_rows, "days": day_rows,
        "strips": strip_rows, "cast": cast_rows,
        "dod": dod_rows, "turnarounds": turnarounds,
        "captions": caption_rows,
        "stats": {
            "scenes": len(scene_rows),
            "days": len(day_rows),
            "strips": len(strip_rows),
            "cast": len(cast_rows),
            "total_frames": int(round(duration * fps_value)),
            "pages_eighths": total_eighths,
            "total_pages": round(total_eighths / 8.0, 6),
            "scheduled_pages": round(
                sum(d["pages"] for d in day_rows), 6),
            "total_hours": round(
                sum(d["est_hours"] for d in day_rows), 6),
            "capacity_hours": round(sum(
                d["capacity_hours"] for d in day_rows), 6),
            "company_moves": total_moves,
            "day_scenes": sum(d["day_scenes"]
                              for d in day_rows),
            "night_scenes": sum(d["night_scenes"]
                                for d in day_rows),
            "min_turnaround": min_turnaround,
            "max_hold_days": max(
                (r["hold_days"] for r in dod_rows), default=0),
            "bad_scenes": sorted(set(bad_scenes)),
            "bad_days": sorted(set(bad_days)),
            "bad_cast": sorted(set(bad_cast)),
            "bad_strips": sorted(set(bad_strips)),
            "duplicate_scenes": _duplicates(scene_rows),
            "duplicate_days": _duplicates(day_rows),
            "duplicate_cast": _duplicates(cast_rows),
            "unknown_scenes": sorted(set(unknown_scenes)),
            "unknown_days": sorted(set(unknown_days)),
            "unknown_cast": sorted(set(unknown_cast)),
            "double_scheduled": double_scheduled,
            "unscheduled": unscheduled,
            "over_capacity": sorted(set(over_capacity)),
            "turnaround_short": sorted(set(turnaround_short)),
            "timeline_outside": sorted(set(timeline_outside)),
            "company_move_heavy": sorted(
                set(company_move_heavy)),
            "night_heavy": sorted(set(night_heavy)),
            "long_hold": sorted(set(long_hold)),
            "tight_capacity": sorted(set(tight_capacity)),
            "empty_days": sorted(set(empty_days)),
            "unused": sorted(set(unused)),
            "unlabelled": [r["id"] for r in
                           scene_rows + day_rows + cast_rows
                           if not r["label"]],
            "duplicate_labels": {
                k: v for k, v in sorted(labels.items())
                if len(v) > 1},
            "caption_coverage": round(
                cap_covered / duration, 6),
            "fast_captions": fast_captions,
            "no_scenes": not scene_rows,
            "no_days": not day_rows,
            "no_strips": not strip_rows}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def stripboard_at(title, scenes, days, strips, duration_s,
                  day_index=None, time_s=None, **kwargs):
    """One shooting day's strips/cast/pages by day
    index or timeline time; out-of-range refused."""
    req = stripboard_compile(title, scenes, days, strips,
                             duration_s, **kwargs)
    if (day_index is None) == (time_s is None):
        raise ValueError(
            "give exactly one of day_index or time_s")
    count = len(req["days"])
    if day_index is not None:
        value = _num(day_index, "day_index")
        if value != int(value) or not (0 <= value < count):
            raise ValueError(
                "day_index %s outside 0..%d"
                % (value, count - 1))
        index, when = int(value), None
    else:
        when = _num(time_s, "time")
        if when < 0 or when > req["duration_s"] or not count:
            raise ValueError(
                "time %ss outside 0..%ss"
                % (when, req["duration_s"]))
        index = min(count - 1, int(
            when / req["duration_s"] * count))
    day = req["days"][index]
    by_id = _by_id(req["scenes"])
    return {
        "day_index": index, "day": day["id"],
        "label": day["label"],
        "t": round(when, 6) if when is not None else None,
        "scenes": list(day["scenes"]),
        "strips": [{
            "scene": s["scene"], "sequence": s["sequence"],
            "location": by_id[s["scene"]]["location"],
            "int_ext": by_id[s["scene"]]["int_ext"],
            "day_night": by_id[s["scene"]]["day_night"],
            "pages": by_id[s["scene"]]["pages"],
            "est_hours": by_id[s["scene"]]["est_hours"],
            "cast": list(by_id[s["scene"]]["cast"])}
            for s in day["strips"]],
        "cast": list(day["cast"]),
        "pages": day["pages"],
        "pages_eighths": day["pages_eighths"],
        "est_hours": day["est_hours"],
        "capacity_hours": day["capacity_hours"],
        "moves": day["moves"],
        "cross_day_move": day["cross_day_move"],
        "start_hour": day["start_hour"],
        "wrap_hour": day["wrap_hour"]}


def stripboard_dod_json_text(title, scenes, days, strips,
                             duration_s, **kwargs):
    """Day-out-of-days + per-day schedule as JSON."""
    req = stripboard_compile(title, scenes, days, strips,
                             duration_s, **kwargs)
    payload = {"title": req["title"],
               "duration_s": req["duration_s"],
               "fps": req["fps"],
               "total_pages": req["stats"]["total_pages"],
               "company_moves":
                   req["stats"]["company_moves"],
               "min_turnaround":
                   req["stats"]["min_turnaround"],
               "sha256": req["sha256"],
               "days": [{
                   "day": d["id"], "index": d["index"],
                   "scenes": d["scenes"],
                   "pages": d["pages"],
                   "est_hours": d["est_hours"],
                   "capacity_hours": d["capacity_hours"],
                   "moves": d["moves"],
                   "cast": d["cast"]}
                   for d in req["days"]],
               "dod": req["dod"],
               "turnarounds": req["turnarounds"]}
    return json.dumps(payload, indent=2,
                      ensure_ascii=False) + "\n"


def stripboard_dod_csv_text(title, scenes, days, strips,
                            duration_s, **kwargs):
    """Day-out-of-days rows as CSV text."""
    payload = json.loads(stripboard_dod_json_text(
        title, scenes, days, strips, duration_s, **kwargs))
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(["cast", "label", "first_day",
                     "last_day", "work_days",
                     "hold_days", "span_days", "scenes"])
    for row in payload["dod"]:
        writer.writerow([
            row["id"], row["label"], row["first_day"],
            row["last_day"], row["work_days"],
            row["hold_days"], row["span_days"],
            row["scenes"]])
    return buffer.getvalue()


def stripboard_chapters_text(title, scenes, days, strips,
                             duration_s, **kwargs):
    """One chapter line per day + scene + cast rows."""
    req = stripboard_compile(title, scenes, days, strips,
                             duration_s, **kwargs)
    rows = []
    for day in req["days"]:
        rows.append(
            "day %s scenes %s pages %.3f hours %.2f/%.2f "
            "moves %d cast %s %s"
            % (day["id"], "+".join(day["scenes"]) or "none",
               day["pages"], day["est_hours"],
               day["capacity_hours"], day["moves"],
               "+".join(day["cast"]) or "none",
               day["label"]))
    for row in req["scenes"]:
        rows.append(
            "scene %s %s %s %s pages %.3f hours %.2f "
            "day %s cast %s %s"
            % (row["id"], row["int_ext"], row["location"],
               row["day_night"], row["pages"],
               row["est_hours"],
               row["scheduled_day"] or "none",
               "+".join(row["cast"]) or "none",
               row["label"]))
    for row in req["dod"]:
        rows.append(
            "cast %s work %d hold %d span %d %s..%s %s"
            % (row["id"], row["work_days"],
               row["hold_days"], row["span_days"],
               row["first_day"], row["last_day"],
               row["label"]))
    return "\n".join(rows) + "\n"


def stripboard_manifest_text(title, scenes, days, strips,
                             duration_s, **kwargs):
    """Stripboard manifest with schedule counts."""
    req = stripboard_compile(title, scenes, days, strips,
                             duration_s, **kwargs)
    st = req["stats"]
    rows = ["# stripboard %s %.3fs %dfps %d scenes "
            "%d days %d strips %d cast pages %.3f "
            "hours %.2f/%.2f moves %d captions %.0f%% "
            "sha %s"
            % (req["title"], req["duration_s"], req["fps"],
               st["scenes"], st["days"], st["strips"],
               st["cast"], st["total_pages"],
               st["total_hours"], st["capacity_hours"],
               st["company_moves"],
               100 * st["caption_coverage"],
               req["sha256"][:16])]
    for day in req["days"]:
        rows.append(
            "day %s scenes %s pages %.3f hours %.2f/%.2f "
            "moves %d wrap %.2f %s"
            % (day["id"], "+".join(day["scenes"]) or "none",
               day["pages"], day["est_hours"],
               day["capacity_hours"], day["moves"],
               day["wrap_hour"], day["label"]))
    rows.append(
        "min-turnaround %s max-hold %d "
        "over-capacity %s unscheduled %s"
        % (st["min_turnaround"], st["max_hold_days"],
           st["over_capacity"] or "none",
           st["unscheduled"] or "none"))
    return "\n".join(rows) + "\n"


def stripboard_png_bytes(title, scenes, days, strips,
                         duration_s, **kwargs):
    """Stripboard columns per day + DOD sheet."""
    from PIL import Image, ImageDraw
    req = stripboard_compile(title, scenes, days, strips,
                             duration_s, **kwargs)
    st = req["stats"]
    by_id = _by_id(req["scenes"])
    img = Image.new("RGB", (1100, 760), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "stripboard %s: %d scenes %d days %d cast "
              "pages %.2f moves %d"
              % (req["title"], st["scenes"], st["days"],
                 st["cast"], st["total_pages"],
                 st["company_moves"]),
              fill=(240, 240, 245))
    count = max(len(req["days"]), 1)
    col_w = 1040 // count
    for index, day in enumerate(req["days"]):
        x0 = 30 + index * col_w
        colour = _PALETTE_RGB[index % len(_PALETTE_RGB)]
        draw.rectangle([x0, 60, x0 + col_w - 12, 470],
                       outline=(200, 200, 215), width=2)
        draw.text((x0 + 10, 72),
                  "%s %s" % (day["id"], day["label"][:18]),
                  fill=colour)
        draw.text((x0 + 10, 94),
                  "pages %.2f hrs %.1f/%.1f"
                  % (day["pages"], day["est_hours"],
                     day["capacity_hours"]),
                  fill=(240, 240, 245))
        draw.text((x0 + 10, 114),
                  "start %.1f wrap %.1f moves %d"
                  % (day["start_hour"], day["wrap_hour"],
                     day["moves"]),
                  fill=(180, 200, 255))
        y = 142
        for strip in day["strips"]:
            scene = by_id[strip["scene"]]
            fill = (52, 72, 110) \
                if scene["day_night"] == "DAY" \
                else (70, 52, 100)
            draw.rectangle([x0 + 8, y, x0 + col_w - 20,
                            y + 52], fill=fill,
                           outline=colour)
            draw.text((x0 + 16, y + 6),
                      "%d %s %s %s" % (
                          strip["sequence"], scene["id"],
                          scene["int_ext"],
                          scene["day_night"]),
                      fill=(240, 240, 245))
            draw.text((x0 + 16, y + 24),
                      "%s p%.2f h%.1f" % (
                          scene["location"][:16],
                          scene["pages"],
                          scene["est_hours"]),
                      fill=(200, 220, 255))
            y += 62
        draw.text((x0 + 10, 440),
                  "cast %s" % ("+".join(day["cast"])
                               or "none"),
                  fill=(180, 240, 200))
    draw.text((30, 492), "day-out-of-days",
              fill=(240, 240, 245))
    y = 520
    for row in req["dod"]:
        draw.text((30, y),
                  "%s %s work %d hold %d span %d %s..%s"
                  % (row["id"], row["label"][:20],
                     row["work_days"], row["hold_days"],
                     row["span_days"], row["first_day"],
                     row["last_day"]),
                  fill=(180, 220, 255))
        for day in req["days"]:
            x0 = 520 + day["index"] * 90
            mark = "W" if day["id"] in row["work_day_ids"] \
                else ("." if row["first_index"] is not None
                      and row["first_index"] <= day["index"]
                      <= row["last_index"] else " ")
            draw.rectangle([x0, y, x0 + 70, y + 18],
                           outline=(200, 200, 215))
            draw.text((x0 + 28, y + 3), mark,
                      fill=(242, 194, 48))
        y += 28
    notes = [
        "hours %.2f/%.2f moves %d min-turnaround %s "
        "max-hold %d" % (st["total_hours"],
                         st["capacity_hours"],
                         st["company_moves"],
                         st["min_turnaround"],
                         st["max_hold_days"]),
        "over-capacity %s unscheduled %s captions %.0f%%"
        % (st["over_capacity"] or "none",
           st["unscheduled"] or "none",
           100 * st["caption_coverage"]),
        "stripboard sha %s" % req["sha256"][:16]]
    y = max(y + 8, 640)
    for note in notes:
        draw.text((30, y), note[:88],
                  fill=(180, 240, 200))
        y += 24
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def stripboard_svg_text(title, scenes, days, strips,
                        duration_s, **kwargs):
    """Stripboard columns + DOD marks as SVG."""
    req = stripboard_compile(title, scenes, days, strips,
                             duration_s, **kwargs)
    by_id = _by_id(req["scenes"])
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="640">',
           '<rect width="1100" height="640" '
           'fill="#181820"/>']
    count = max(len(req["days"]), 1)
    col_w = 1040 // count
    for index, day in enumerate(req["days"]):
        x0 = 30 + index * col_w
        colour = _PALETTE_HEX[index % len(_PALETTE_HEX)]
        out.append(
            '<rect id="day-%s" x="%d" y="50" width="%d" '
            'height="380" fill="none" stroke="#c8c8d7" '
            'stroke-width="2"/>'
            % (day["id"], x0, col_w - 12))
        out.append(
            '<text x="%d" y="76" fill="%s" '
            'font-size="13">%s pages %.2f hrs %.1f/%.1f'
            '</text>' % (x0 + 10, colour, day["id"],
                         day["pages"], day["est_hours"],
                         day["capacity_hours"]))
        y = 96
        for strip in day["strips"]:
            scene = by_id[strip["scene"]]
            out.append(
                '<rect id="strip-%s" x="%d" y="%d" '
                'width="%d" height="48" fill="#34486e" '
                'stroke="%s"/>'
                % (scene["id"], x0 + 8, y, col_w - 28,
                   colour))
            out.append(
                '<text x="%d" y="%d" fill="#f0f0f5" '
                'font-size="12">%d %s %s %s %s p%.2f'
                '</text>'
                % (x0 + 16, y + 28, strip["sequence"],
                   scene["id"], scene["int_ext"],
                   scene["location"], scene["day_night"],
                   scene["pages"]))
            y += 58
    y = 470
    for row in req["dod"]:
        out.append(
            '<text id="dod-%s" x="30" y="%d" '
            'fill="#b4c8ff" font-size="12">%s work %d '
            'hold %d span %d %s..%s</text>'
            % (row["id"], y, row["id"], row["work_days"],
               row["hold_days"], row["span_days"],
               row["first_day"], row["last_day"]))
        y += 26
    out.append(
        '<text x="30" y="620" fill="#b4f0c8" '
        'font-size="13">stripboard %s: %d scenes, '
        '%d days, pages %.2f, moves %d</text>'
        % (req["title"], req["stats"]["scenes"],
           req["stats"]["days"],
           req["stats"]["total_pages"],
           req["stats"]["company_moves"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _compile_kwargs(d):
    return {"fps": d.get("fps", 24),
            "cast": d.get("cast"),
            "captions": d.get("captions")}


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("stripboard-board-undeclared", "error",
            "board name not declared", "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("stripboard-licence", "error",
            "licence %r is not contract-only "
            "(Method Schedule/methodschedule licence "
            "unverified; host outside, no code copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = stripboard_compile(
            d.get("title"), d.get("scenes"),
            d.get("days"), d.get("strips"),
            d.get("duration_s"), **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("stripboard-invalid-input", "error", str(exc),
            "declare a schedule the compiler can hold",
            "scenes")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"scenes": st["scenes"],
                 "days": st["days"],
                 "strips": st["strips"],
                 "sha256": proof["sha256"]}
        if st["no_scenes"] or st["no_days"] \
                or st["no_strips"]:
            add("stripboard-empty-schedule", "error",
                "scenes %d days %d strips %d declared"
                % (st["scenes"], st["days"], st["strips"]),
                "declare scenes, days and strips", "scenes")
        if st["duplicate_scenes"] or st["duplicate_days"] \
                or st["duplicate_cast"]:
            add("stripboard-duplicate-id", "error",
                "duplicate scene(s) %s day(s) %s cast %s"
                % (st["duplicate_scenes"],
                   st["duplicate_days"],
                   st["duplicate_cast"]),
                "one id per item", "scenes")
        if st["bad_scenes"] or st["bad_cast"]:
            add("stripboard-bad-scene", "error",
                "bad scene(s) %s bad cast %s"
                % (st["bad_scenes"], st["bad_cast"]),
                "location, INT/EXT, DAY/NIGHT, positive "
                "pages in eighths and est hours", "scenes")
        if st["bad_days"] or st["bad_strips"]:
            add("stripboard-bad-day", "error",
                "bad day(s) %s bad strip(s) %s"
                % (st["bad_days"], st["bad_strips"][:8]),
                "positive capacity, start hour in day, "
                "unique positive strip sequence", "days")
        if st["unknown_scenes"] or st["unknown_days"] \
                or st["unknown_cast"]:
            add("stripboard-unknown-ref", "error",
                "unknown scene(s) %s day(s) %s cast %s"
                % (st["unknown_scenes"], st["unknown_days"],
                   st["unknown_cast"]),
                "strip only declared scenes, days, cast",
                "strips")
        if st["double_scheduled"]:
            add("stripboard-double-scheduled", "error",
                "scene(s) stripped more than once: %s"
                % (st["double_scheduled"],),
                "one strip per scene", "strips")
        if st["unscheduled"]:
            add("stripboard-unscheduled", "error",
                "scene(s) never stripped: %s"
                % (st["unscheduled"],),
                "strip every declared scene", "strips")
        if st["over_capacity"]:
            add("stripboard-over-capacity", "error",
                "estimated hours over capacity on day(s): %s"
                % (st["over_capacity"],),
                "move strips or raise declared capacity",
                "turnaround")
        if st["turnaround_short"]:
            add("stripboard-turnaround", "error",
                "turnaround under %.0fh between: %s"
                % (STRIPBOARD_TURNAROUND_MIN,
                   st["turnaround_short"]),
                "wrap earlier or start the next day later",
                "turnaround")
        if st["timeline_outside"]:
            add("stripboard-timeline-outside", "error",
                "caption(s) outside the %.3fs piece: %s"
                % (proof["duration_s"],
                   st["timeline_outside"][:8]),
                "keep captions inside the duration",
                "captioned")
        if st["caption_coverage"] < 0.5:
            add("stripboard-caption-coverage", "error",
                "captions cover only %.0f%% of the "
                "timeline"
                % (100 * st["caption_coverage"]),
                "caption at least half the timeline",
                "captioned")
        if st["unlabelled"]:
            add("stripboard-unlabelled", "warning",
                "unlabelled id(s) %s" % (st["unlabelled"],),
                "label every scene, day and cast element",
                "scenes")
        if st["company_move_heavy"]:
            add("stripboard-company-move", "warning",
                "%d+ company moves on day(s): %s"
                % (STRIPBOARD_MOVE_WARN,
                   st["company_move_heavy"]),
                "group strips by location", "strips")
        if st["night_heavy"]:
            add("stripboard-night-heavy", "warning",
                "most strips are night on day(s): %s"
                % (st["night_heavy"],),
                "balance day and night work", "days")
        if st["long_hold"]:
            add("stripboard-long-hold", "warning",
                "cast held %d+ idle days: %s"
                % (STRIPBOARD_HOLD_WARN, st["long_hold"]),
                "tighten the schedule or release cast",
                "dod")
        if st["tight_capacity"]:
            add("stripboard-tight-capacity", "warning",
                "day(s) at %.0f%%+ of capacity: %s"
                % (100 * STRIPBOARD_TIGHT_WARN,
                   st["tight_capacity"]),
                "leave slack for overruns", "turnaround")
        if st["empty_days"]:
            add("stripboard-empty-day", "warning",
                "declared day(s) with no strips: %s"
                % (st["empty_days"],),
                "use or drop declared days", "days")
        if st["unused"]:
            add("stripboard-unused", "warning",
                "cast declared but never scheduled: %s"
                % (st["unused"],),
                "use or drop declared cast", "dod")
        if st["duplicate_labels"]:
            add("stripboard-duplicate-label", "warning",
                "label(s) shared: %s"
                % (st["duplicate_labels"],),
                "one label per item", "scenes")
        if st["fast_captions"]:
            add("stripboard-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "captioned")
        if complete:
            if rendered != proof:
                add("stripboard-rendered-mismatch",
                    "error",
                    "rendered stripboard compile "
                    "differs from stripboard_compile "
                    "output",
                    "ship stripboard_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in STRIPBOARD_STATUSES:
        add("stripboard-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("stripboard-output-failed", "error",
            "stripboard marked failed",
            "recompile the schedule; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "stripboard", raw, accepted,
        errors_first=True)


def _evaluate(d):
    return _gate_evaluate(_raw_findings,
                          _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, "stripboard",
        ("board", "licence", "title", "scenes",
         "days", "strips", "duration_s"),
        _compile_kwargs)


def stripboard_plan(d):
    """Plan the stripboard gate. ``d`` is {"board":
    {"name"}, "licence": "contract-only", "title",
    "scenes", "days", "strips", "duration_s", "fps",
    "cast", "captions", "rendered":
    <stripboard_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    return _gate_plan("stripboard", _normalise,
                      _evaluate, d)


def stripboard_check(plan):
    """Validate a :func:`stripboard_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("stripboard", "a",
                       _evaluate,
                       stripboard_coverage, plan)


def stripboard_report(plan):
    """Gate result + per-code counts for one piece."""
    return _gate_report(stripboard_check,
                        stripboard_text, plan)


def stripboard_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("stripboard",
                      stripboard_check, plan)


def stripboard_coverage():
    """The seven stripboard guarantees, all
    enforced, plus honest pipeline coverage: this
    module compiles the declared schedule itself
    (scenes, days, strip order, pages, hours vs
    capacity, company moves, turnaround, cast
    day-out-of-days with JSON/CSV export, caption
    coverage); the scheduling host (Method
    Schedule/methodschedule licence unverified,
    contract only), call-sheet sending and host
    file write stay outside."""
    return _gate_coverage(
        STRIPBOARD_GUARANTEES, [
            ("declared", "covered",
             "board, contract-only licence"),
            ("scenes", "covered",
             "location, INT/EXT, pages, cast, hours"),
            ("days", "covered",
             "capacity, start hour, strip order"),
            ("strips", "covered",
             "exactly-once, company moves"),
            ("turnaround", "covered",
             "capacity, wrap, twelve-hour minimum"),
            ("dod", "covered",
             "work/hold/span, JSON and CSV export"),
            ("captioned", "covered",
             "coverage, reading speed, renders")])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title,
    scenes, days, strips, duration_s} فيُجمَّع
    الجدول هنا (mode: "measure")؛ بلا مخرج تُحكم
    الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "stripboard needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("scenes") is None \
                or bundle.get("days") is None \
                or bundle.get("strips") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "stripboard needs rendered, or "
                "title+scenes+days+strips+duration_s")
        bundle["rendered"] = stripboard_compile(
            bundle["title"], bundle["scenes"],
            bundle["days"], bundle["strips"],
            bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = stripboard_report(
        stripboard_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة لوحة الشرائط: مشاهد معلنة بموقع "
        "وداخلي/خارجي ونهاري/ليلي وصفحات بالأثمان "
        "وعناصر تمثيل وساعات تقديرية وأيام تصوير "
        "بسعة وساعة بدء وشرائط مرتّبة تُسند كل "
        "مشهد مرة واحدة، تُجمَّع إلى صفحات وساعات "
        "مقابل السعة وحركات شركة ووقت انعطاف "
        "وجدول يوم-خارج-أيام للتمثيل JSON وCSV، "
        "وغير المجدول والمكرر وفوق السعة وقصير "
        "الانعطاف والمجهول يحظرون، وورقة لوحة "
        "PNG ومخطط SVG وفصول وبيان قبل الشحن "
        "(stripboard schedule scenes days strips "
        "pages capacity turnaround day-out-of-days "
        "dod cast company moves wrap)",
        "board{name}, licence, title, scenes, "
        "days, strips, duration_s, fps?, cast?, "
        "captions?, rendered? | "
        "title+scenes+days+strips+duration_s, "
        "accepted?"),
}
