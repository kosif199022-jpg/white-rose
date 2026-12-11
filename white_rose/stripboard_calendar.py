"""Export estimated shooting days as a local, importable iCalendar file."""

import argparse
from datetime import date, datetime, time, timedelta, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from .stripboard import stripboard_compile

UTC = timezone.utc
_REQUIRED = ("scenes", "days", "strips")
_FATAL = (
    "bad_cast", "bad_days", "bad_scenes", "bad_strips", "double_scheduled",
    "duplicate_cast", "duplicate_days", "duplicate_scenes", "no_days", "no_scenes",
    "no_strips", "over_capacity", "unknown_cast", "unknown_days", "unknown_scenes",
    "unscheduled", "empty_days",
)


def _text(value):
    if any((ord(c) < 32 and c not in "\r\n\t") or ord(c) == 127 for c in value):
        raise ValueError("Calendar fields cannot contain control characters")
    return (value.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,")
            .replace("\r\n", "\n").replace("\r", "\n").replace("\n", "\\n"))


def _fold(line):
    # RFC 5545: 75 octets, not characters. Never split a UTF-8 code point.
    parts, current = [], bytearray()
    for char in line:
        encoded = char.encode("utf-8")
        if len(current) + len(encoded) > 75:
            parts.append(bytes(current))
            current = bytearray(b" ")
        current.extend(encoded)
    parts.append(bytes(current))
    return b"\r\n".join(parts)


def _utc(naive, zone):
    valid = set()
    for fold in (0, 1):
        candidate = naive.replace(tzinfo=zone, fold=fold).astimezone(UTC)
        if candidate.astimezone(zone).replace(tzinfo=None) == naive:
            valid.add(candidate)
    if len(valid) != 1:
        raise ValueError(f"Ambiguous or nonexistent local shooting time: {naive}")
    return valid.pop()


def _ical_time(instant):
    instant = instant.astimezone(UTC)
    return f"{instant.year:04d}" + instant.strftime("%m%dT%H%M%SZ")


def export_calendar(job, dates, timezone_name, calendar_id, *, stamp=None):
    """Return an ICS with one event per explicit shooting date; no invitations."""
    if not isinstance(job, dict) or not isinstance(dates, dict):
        raise ValueError("Supply a stripboard and explicit dates keyed by day ID")
    if not isinstance(calendar_id, str) or not re.fullmatch(r"[A-Za-z0-9_.-]{1,100}", calendar_id):
        raise ValueError("A stable calendar ID (letters, digits, _, -, .) is required")
    for key in ("scenes", "days", "strips", "cast", "captions"):
        value = job.get(key)
        if key in _REQUIRED or value is not None:
            if not isinstance(value, list) or len(value) > (366 if key == "days" else 2000):
                raise ValueError(f"Invalid or too many stripboard rows: {key}")
    compiled = stripboard_compile(
        job.get("title"), job["scenes"], job["days"], job["strips"],
        job.get("duration_s"), fps=job.get("fps", 24), cast=job.get("cast"),
        captions=job.get("captions"),
    )
    failed = [name for name in _FATAL if compiled["stats"][name]]
    if failed:
        raise ValueError("Invalid stripboard: " + ", ".join(failed))
    zone = ZoneInfo(timezone_name)
    stamp = datetime.now(UTC) if stamp is None else stamp
    if not isinstance(stamp, datetime) or stamp.utcoffset() is None:
        raise ValueError("Calendar timestamp must include an offset")
    days = compiled["days"]
    if set(dates) != {day["id"] for day in days}:
        raise ValueError("Supply one calendar date per scheduled day, without extras")

    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//White Rose//Stripboard Calendar//EN",
             "CALSCALE:GREGORIAN"]
    scenes = {scene["id"]: scene for scene in compiled["scenes"]}
    cast = {member["id"]: member["label"] or member["id"] for member in compiled["cast"]}
    previous_date = previous_wrap = None
    for day in days:
        day_id = day["id"]
        day_text = dates[day_id]
        if not isinstance(day_text, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", day_text):
            raise ValueError("Calendar dates must use YYYY-MM-DD")
        day_date = date.fromisoformat(day_text)
        if previous_date is not None and day_date <= previous_date:
            raise ValueError("Shooting dates must be strictly increasing in stripboard order")
        previous_date = day_date
        if not 0 < day["est_hours"] <= 24:
            raise ValueError("A shooting day must have between 0 and 24 hours of estimated work")
        midnight = datetime.combine(day_date, time())
        start = _utc(midnight + timedelta(seconds=round(day["start_hour"] * 3600)), zone)
        wrap = _utc(midnight + timedelta(seconds=round(day["wrap_hour"] * 3600)), zone)
        if wrap <= start or (previous_wrap is not None and start < previous_wrap):
            raise ValueError("Invalid or overlapping shooting-day times")
        previous_wrap = wrap
        title = f'{compiled["title"]} | {day["label"] or day_id}'
        desc = ["الانتهاء تقديري بحسب مدد المشاهد.",
                "المشاهد بالترتيب:"]
        for i, sid in enumerate(day["scenes"], 1):
            scene = scenes[sid]
            desc.append(f'{i}. {sid}: {scene["label"] or sid} ({scene["location"]})')
        if day["cast"]:
            desc.append("طاقم التمثيل: " + "، ".join(cast.get(c, c) for c in day["cast"]))
        locations = list(dict.fromkeys(scenes[sid]["location"] for sid in day["scenes"]))
        uid = sha256(json.dumps([calendar_id, day_id], ensure_ascii=False).encode()).hexdigest()
        description = "\n".join(desc)
        lines.extend(("BEGIN:VEVENT", f"UID:{uid}@white-rose.local",
                      f"DTSTAMP:{_ical_time(stamp)}", f"DTSTART:{_ical_time(start)}",
                      f"DTEND:{_ical_time(wrap)}", f"SUMMARY:{_text(title)}",
                      f"LOCATION:{_text('، '.join(locations))}",
                      f"DESCRIPTION:{_text(description)}", "END:VEVENT"))
    lines.append("END:VCALENDAR")
    return b"\r\n".join(_fold(line) for line in lines) + b"\r\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("job", type=Path)
    ap.add_argument("output", type=Path)
    ap.add_argument("--timezone", required=True, help="IANA zone such as Asia/Riyadh")
    ap.add_argument("--calendar-id", required=True)
    ap.add_argument("--date", action="append", nargs=2, metavar=("DAY", "YYYY-MM-DD"), required=True)
    args = ap.parse_args(argv)
    try:
        if not args.job.is_file():
            raise ValueError("Expected a regular stripboard JSON file")
        with args.job.open("rb") as f:
            raw = f.read(1_000_001)
        if len(raw) > 1_000_000:
            raise ValueError("Stripboard JSON exceeds 1 MB")
        dates = dict(args.date)
        if len(dates) != len(args.date):
            raise ValueError("Each shooting day must be specified once")
        ics = export_calendar(json.loads(raw), dates, args.timezone, args.calendar_id)
        with args.output.open("xb") as out:
            out.write(ics)
    except (ValueError, TypeError, OSError, OverflowError, ZoneInfoNotFoundError) as exc:
        ap.exit(2, f"Stripboard calendar: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
