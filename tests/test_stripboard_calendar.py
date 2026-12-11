from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from white_rose.stripboard_calendar import export_calendar


STAMP = datetime(2026, 12, 11, 11, tzinfo=timezone.utc)
DEMO = Path(__file__).resolve().parents[1] / "examples" / "stripboard_demo.json"
DATES = {"d1": "2027-01-09", "d2": "2027-01-11", "d3": "2027-01-12"}


def job():
    return json.loads(DEMO.read_text(encoding="utf-8"))["sample_application"]


def unfolded(raw):
    return raw.replace(b"\r\n ", b"").decode("utf-8")


class StripboardCalendarTests(unittest.TestCase):
    def test_actual_shifts_use_dates_and_utc_and_order(self):
        source = job()
        source["days"][2]["start_hour"] = 22
        raw = export_calendar(source, DATES, "Asia/Riyadh", "take-1", stamp=STAMP)
        text = unfolded(raw)
        self.assertEqual(text.count("BEGIN:VEVENT"), 3)
        self.assertIn("DTSTART:20270109T040000Z\r\nDTEND:20270109T130000Z", text)
        self.assertIn("DTSTART:20270111T040000Z\r\nDTEND:20270111T110000Z", text)
        self.assertIn("DTSTART:20270112T190000Z\r\nDTEND:20270112T220000Z", text)
        self.assertIn("1. sc1: kitchen arrival", text)
        self.assertLess(text.index("2. sc2"), text.index("3. sc3"))
        self.assertNotIn("ATTENDEE:", text)
        self.assertNotIn("ORGANIZER:", text)
        self.assertNotIn("METHOD:", text)
        self.assertNotIn("VALARM", text)
        midnight = export_calendar(source, DATES, "Etc/UTC", "take-1", stamp=STAMP)
        self.assertIn("DTSTART:20270112T220000Z\r\nDTEND:20270113T010000Z", unfolded(midnight))

    def test_long_arabic_text_round_trips_without_extra_properties(self):
        scene = job()
        scene["title"] = "الوردة البيضاء " * 10 + "؛ شتاء, صيف; مسار\\تجربة\r\nATTENDEE:someone"
        raw = export_calendar(scene, DATES, "Asia/Riyadh", "take-1", stamp=STAMP)
        for line in raw.split(b"\r\n"):
            self.assertLessEqual(len(line), 75)
            line.decode("utf-8")
        text = unfolded(raw)
        self.assertIn("شتاء\\, صيف\\; مسار\\\\تجربة\\nATTENDEE:someone", text)
        self.assertNotIn("\r\nATTENDEE:", text)
        scene["title"] = "عنوان جديد"
        other = unfolded(export_calendar(scene, DATES, "Asia/Riyadh", "take-1", stamp=STAMP))
        self.assertEqual([x for x in text.splitlines() if x.startswith("UID:")],
                         [x for x in other.splitlines() if x.startswith("UID:")])

    def test_ambiguous_nonexistent_times_and_missing_dates_are_rejected(self):
        fixture = job()
        with self.assertRaisesRegex(ValueError, "without extras"):
            export_calendar(fixture, {}, "Asia/Riyadh", "take-1", stamp=STAMP)
        duplicate = dict(DATES, d2=DATES["d1"])
        with self.assertRaisesRegex(ValueError, "strictly increasing"):
            export_calendar(fixture, duplicate, "Asia/Riyadh", "take-1", stamp=STAMP)
        fixture["days"][0]["start_hour"] = 2.5
        with self.assertRaisesRegex(ValueError, "nonexistent"):
            export_calendar(fixture, {"d1":"2027-03-14", "d2":"2027-03-16", "d3":"2027-03-17"},
                            "America/New_York", "take-1", stamp=STAMP)
        fixture["days"][0]["start_hour"] = 1.5
        with self.assertRaisesRegex(ValueError, "Ambiguous"):
            export_calendar(fixture, {"d1":"2027-11-07", "d2":"2027-11-09", "d3":"2027-11-10"},
                            "America/New_York", "take-1", stamp=STAMP)

    def test_cli_refuses_overwrite_and_overlapping_days(self):
        with tempfile.TemporaryDirectory() as folder:
            source, dest = (Path(folder) / p for p in ("shoot.json", "shoot.ics"))
            fixture = job()
            source.write_text(json.dumps(fixture), encoding="utf-8")
            flags = ["--timezone", "Asia/Riyadh", "--calendar-id", "shoot-41"]
            dates = dict(DATES, d2="2027-01-10")
            for day, date in dates.items():
                flags += ["--date", day, date]
            cmd = [sys.executable, "-m", "white_rose.stripboard_calendar", str(source), str(dest), *flags]
            subprocess.run(cmd, check=True, capture_output=True)
            original = dest.read_bytes()
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
            self.assertEqual(dest.read_bytes(), original)
            fixture["days"][0]["start_hour"] = 23
            self.assertRaisesRegex(ValueError, "overlapping", export_calendar,
                                   fixture, dates, "Asia/Riyadh", "take-1", stamp=STAMP)
