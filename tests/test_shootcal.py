"""اختبارات بوابة film.shootcal (تقويم تصوير، run150).

أيام ومشاهد وتمثيل وتعليقات إثبات القلم الحي
نفسها (shootcal-demo: 3 أيام، 6 مشاهد،
12 ثانية)؛ حقائق الإثبات معاد إنتاجها: مجدولة
6، صفحات 17.0، تعارضات 0، تعليقات 100%،
at(d2) مشهدان و6.0 صفحات. التجميع bb186102…
والجيدة 55ab68c1… والسيئة 0508344f… (رخصة
MIT وتعليقات فارغة، خطآن) والتحذيرية
80a340c6… (مشاهد بلا عناوين) وat(d2)
‏7382e6f8… وSVG ‏d554f788… والفصول
9498480d… والبيان c8662e29… وأيام JSON
‏2ee03a3e… وCSV ‏37ef3d45… وتقرير القلم
22971101… وdemo القلم ef7620fc… كلها مطابقة
للقلم. PNG الخام d59a0194… وورقة القلم
المنشورة مركّبة f095d56b….
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, shootcal

GOOD_SHA = ("55ab68c134c6336f5f02df0325b40c6eebcb448"
            "4f9db20676d79b7152d43721f")
BAD_SHA = ("0508344f1511d9a156d997a4ebbcb6d6f18a660a"
           "82064b0e4d62ff85da240298")
WARN_SHA = ("80a340c62f5a36643fc908a6fbc5f1b101e707b"
            "c04f1f4410b6f2eee2b878822")
COMPILE_SHA = ("bb186102383975caf42794258900777747e1f"
               "c38832ea32e56190a1c50289cee")
AT_SHA = ("7382e6f8a4592ad4849a15fc914c2b31662820b6d"
          "7eec0cd8afcf5fad32ebfca")
SVG_SHA = ("d554f788097db691b19dcd272bc72b33abdc47e2"
           "76fb50a8fbed1edfa29965e7")
CHAPTERS_SHA = ("9498480d80b792c6dd2e192d3ff99a4202ec"
                "bd4a45059964b4c42b5b0d7405c4")
MANIFEST_SHA = ("c8662e29fb1bc1da8b56b038db7ca5551892"
                "add3bb46b7756b72e1dd2d48cc2f")
DAYS_JSON_SHA = ("2ee03a3e61785990a55199332a30564c3dbc"
                 "08e9d6e8d853fc1038168429e56c")
DAYS_CSV_SHA = ("37ef3d45b49c26ea1a8b88cf899c8d853424"
                "cc72f8d6b008064c75d226f34d62")
PNG_SHA = ("d59a01943fcdf8a21255defdf1c66cde05606b31"
           "9f2a716510d384cb79895a73")


def days():
    rows = [("d1", "river bank", "2026-12-14",
             "06:00", "12:00", "15:00", "18:00",
             "05:30"),
            ("d2", "market street", "2026-12-15",
             "07:00", "13:00", "16:00", "19:00",
             "06:30"),
            ("d3", "garden house", "2026-12-16",
             "06:30", "12:30", "15:30", "18:30",
             "06:00")]
    return [{"id": did, "label": label, "date": date,
             "milestones": {
                 "general_call": call, "lunch": lunch,
                 "snack": snack, "wrap": wrap,
                 "basecamp": base}}
            for did, label, date, call, lunch, snack,
            wrap, base in rows]


def scenes():
    rows = [("s1", "dawn arrival", 2.5, 120,
             ["ana", "omar"], "d1"),
            ("s2", "river crossing", 3.0, 150,
             ["ana"], "d1"),
            ("s3", "market chase", 4.0, 180,
             ["omar", "layla"], "d2"),
            ("s4", "stall bargain", 2.0, 90,
             ["layla"], "d2"),
            ("s5", "garden tea", 2.5, 110,
             ["ana", "layla"], "d3"),
            ("s6", "sunset farewell", 3.0, 140,
             ["ana", "layla"], "d3")]
    return [{"id": sid, "label": label, "pages": pages,
             "est_minutes": est, "cast": members,
             "day": day}
            for sid, label, pages, est, members, day
            in rows]


def cast():
    return [{"id": "ana", "label": "Ana lead",
             "unavailable": [], "blackout": []},
            {"id": "omar", "label": "Omar second",
             "unavailable": ["d3"], "blackout": []},
            {"id": "layla", "label": "Layla third",
             "unavailable": [], "blackout": ["d1"]}]


def captions():
    return [{"start_s": 0, "end_s": 6,
             "text": "three shoot days on the calendar"},
            {"start_s": 6, "end_s": 12,
             "text": "call sheets ready for wrap"}]


def bundle(**over):
    data = {"calendar": {"name": "shootcal-demo"},
            "licence": "contract-only",
            "title": "shootcal-demo",
            "days": days(), "scenes": scenes(),
            "cast": cast(), "duration_s": 12.0,
            "captions": captions(),
            "max_day_minutes": 840,
            "lunch_after_minutes": 360,
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = shootcal.shootcal_compile(
            data["title"], data["days"], data["scenes"],
            data["cast"], data["duration_s"],
            captions=data["captions"],
            max_day_minutes=data["max_day_minutes"],
            lunch_after_minutes=
            data["lunch_after_minutes"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    return (("shootcal-demo", days(), scenes(), cast(),
             12.0),
            {"captions": captions(),
             "max_day_minutes": 840,
             "lunch_after_minutes": 360})


def report_of(data):
    return shootcal.shootcal_report(
        shootcal.shootcal_plan(data))


def codes_of(data):
    return {f["code"] for f in
            shootcal.shootcal_check(
                shootcal.shootcal_plan(data))["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class ShootcalCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = shootcal.shootcal_compile(*args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["days"], 3)
        self.assertEqual(st["scenes"], 6)
        self.assertEqual(st["scheduled_scenes"], 6)
        self.assertEqual(st["total_pages"], 17.0)
        self.assertEqual(st["conflicts"], [])
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertEqual(st["boneyard_scenes"], [])

    def test_day_inspector_totals(self):
        args, kwargs = args_kwargs()
        out = shootcal.shootcal_compile(*args, **kwargs)
        d2 = out["days"][1]
        self.assertEqual(d2["scene_count"], 2)
        self.assertEqual(d2["pages"], 6.0)
        self.assertEqual(d2["est_minutes"], 270.0)
        self.assertEqual(d2["day_length_minutes"], 720.0)
        self.assertEqual(d2["lunch_gap_minutes"], 360.0)
        self.assertEqual(d2["milestones"]["general_call"],
                         "07:00")
        ana = out["cast"][0]
        self.assertEqual(ana["scheduled_days"],
                         ["d1", "d3"])

    def test_at_lookup(self):
        args, kwargs = args_kwargs()
        out = shootcal.shootcal_at(
            *args, "d2", **kwargs)
        self.assertEqual(report_sha(out), AT_SHA)
        self.assertEqual(out["day"]["scene_count"], 2)
        self.assertEqual(out["day"]["pages"], 6.0)

    def test_at_boneyard_and_unknown(self):
        args, kwargs = args_kwargs()
        out = shootcal.shootcal_at(
            *args, "boneyard", **kwargs)
        self.assertEqual(out["scene_count"], 0)
        with self.assertRaises(ValueError):
            shootcal.shootcal_at(*args, "d9", **kwargs)

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            shootcal.shootcal_compile(
                "", days(), scenes(), cast(), 12.0)
        with self.assertRaises(ValueError):
            shootcal.shootcal_compile(
                "x", days(), scenes(), cast(), 0)
        with self.assertRaises(ValueError):
            shootcal.shootcal_compile(
                "x", days(), scenes(), cast(), 12.0,
                max_day_minutes=0)
        with self.assertRaises(ValueError):
            shootcal.shootcal_compile(
                "x", days(), scenes(), cast(), 12.0,
                lunch_after_minutes=-1)
        with self.assertRaises(ValueError):
            shootcal.shootcal_compile(
                "x", "nope", scenes(), cast(), 12.0)
        with self.assertRaises(ValueError):
            shootcal.shootcal_compile(
                "x", days(), [{"id": "a",
                               "pages": "many"}],
                cast(), 12.0)
        with self.assertRaises(ValueError):
            shootcal.shootcal_compile(
                "x", days(), scenes(), cast(), 12.0,
                captions=[{"start_s": 2, "end_s": 1,
                           "text": "bad"}])

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            shootcal.shootcal_svg_text(*args, **kwargs)),
            SVG_SHA)
        self.assertEqual(text_sha(
            shootcal.shootcal_chapters_text(
                *args, **kwargs)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            shootcal.shootcal_manifest_text(
                *args, **kwargs)), MANIFEST_SHA)

    def test_days_contents(self):
        args, kwargs = args_kwargs()
        sheet = shootcal.shootcal_days_json_text(
            *args, **kwargs)
        self.assertEqual(text_sha(sheet), DAYS_JSON_SHA)
        payload = json.loads(sheet)
        self.assertEqual(payload["days"], 3)
        self.assertEqual(len(payload["schedule"]), 3)
        csv_text = shootcal.shootcal_days_csv_text(
            *args, **kwargs)
        self.assertEqual(text_sha(csv_text),
                         DAYS_CSV_SHA)
        lines = csv_text.splitlines()
        self.assertTrue(lines[0].startswith("day,label,"))
        self.assertEqual(len(lines), 5)

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = shootcal.shootcal_png_bytes(
            *args, **kwargs)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)


class ShootcalGateTests(unittest.TestCase):
    def test_good_report(self):
        report = report_of(bundle())
        self.assertTrue(report["ok"])
        self.assertTrue(report["shootcal_ready"])
        self.assertEqual(report_sha(report), GOOD_SHA)

    def test_bad_report(self):
        report = report_of(bundle(licence="MIT",
                                  captions=[]))
        self.assertFalse(report["ok"])
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            set(report["by_code"]),
            {"shootcal-licence",
             "shootcal-caption-coverage"})
        self.assertEqual(report_sha(report), BAD_SHA)

    def test_warn_report(self):
        rows = scenes()
        for row in rows:
            row["label"] = ""
        report = report_of(bundle(scenes=rows))
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report_sha(report), WARN_SHA)

    def test_unknown_day_blocks(self):
        rows = scenes()
        rows[0]["day"] = "d9"
        self.assertIn("shootcal-unknown-day",
                      codes_of(bundle(scenes=rows)))

    def test_unknown_cast_blocks(self):
        rows = scenes()
        rows[0]["cast"] = ["ana", "ghost"]
        self.assertIn("shootcal-unknown-cast",
                      codes_of(bundle(scenes=rows)))

    def test_cast_conflict_blocks(self):
        rows = scenes()
        rows[4]["cast"] = ["ana", "omar"]
        self.assertIn("shootcal-cast-conflict",
                      codes_of(bundle(scenes=rows)))

    def test_double_booked_blocks(self):
        rows = scenes()
        rows[0]["cast"] = ["ana", "ana"]
        self.assertIn("shootcal-double-booked",
                      codes_of(bundle(scenes=rows)))

    def test_milestone_order_blocks(self):
        rows = days()
        rows[0]["milestones"]["lunch"] = "05:00"
        self.assertIn("shootcal-milestone-order",
                      codes_of(bundle(days=rows)))

    def test_bad_input_blocks(self):
        rows = scenes()
        rows[0]["pages"] = -1
        self.assertIn("shootcal-bad-input",
                      codes_of(bundle(scenes=rows)))
        bad_days = days()
        bad_days[0]["milestones"]["wrap"] = "late"
        self.assertIn("shootcal-bad-input",
                      codes_of(bundle(days=bad_days)))

    def test_duplicate_and_empty_blocks(self):
        rows = scenes()
        rows[1]["id"] = "s1"
        self.assertIn("shootcal-duplicate-id",
                      codes_of(bundle(scenes=rows)))
        self.assertIn("shootcal-empty",
                      codes_of(bundle(scenes=[])))

    def test_timeline_outside_blocks(self):
        caps = [{"start_s": 0, "end_s": 13,
                 "text": "too long caption here"}]
        self.assertIn("shootcal-timeline-outside",
                      codes_of(bundle(captions=caps)))

    def test_boneyard_warns(self):
        rows = scenes()
        rows[5]["day"] = None
        self.assertIn("shootcal-boneyard",
                      codes_of(bundle(scenes=rows)))

    def test_long_late_overfull_empty_warn(self):
        rows = days()
        rows[0]["milestones"]["wrap"] = "23:00"
        codes = codes_of(bundle(days=rows))
        self.assertIn("shootcal-long-day", codes)
        late = days()
        late[0]["milestones"]["lunch"] = "13:00"
        self.assertIn("shootcal-late-lunch",
                      codes_of(bundle(days=late)))
        heavy = scenes()
        heavy[0]["est_minutes"] = 900
        self.assertIn("shootcal-overfull-day",
                      codes_of(bundle(scenes=heavy)))
        moved = scenes()
        for row in moved:
            if row["day"] == "d3":
                row["day"] = "d2"
        self.assertIn("shootcal-empty-day",
                      codes_of(bundle(scenes=moved)))

    def test_duplicate_label_warns(self):
        rows = scenes()
        rows[1]["label"] = "dawn arrival"
        self.assertIn("shootcal-duplicate-label",
                      codes_of(bundle(scenes=rows)))

    def test_fast_caption_warns(self):
        caps = [{"start_s": 0, "end_s": 6,
                 "text": " ".join(["word"] * 25)},
                {"start_s": 6, "end_s": 12,
                 "text": "call sheets ready for wrap"}]
        self.assertIn("shootcal-fast-caption",
                      codes_of(bundle(captions=caps)))

    def test_calendar_and_status_block(self):
        self.assertIn("shootcal-calendar-undeclared",
                      codes_of(bundle(calendar={})))
        self.assertIn("shootcal-status-unknown",
                      codes_of(bundle(status="shipped")))
        self.assertIn("shootcal-output-failed",
                      codes_of(bundle(status="failed")))

    def test_invalid_input_blocks(self):
        self.assertIn("shootcal-invalid-input",
                      codes_of(bundle(duration_s=-1)))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        self.assertIn("shootcal-rendered-mismatch",
                      codes_of(data))

    def test_waiver_exact_code(self):
        rows = scenes()
        for row in rows:
            row["label"] = ""
        data = bundle(scenes=rows, accepted=[{
            "code": "shootcal-unlabelled",
            "reason": "labels in host calendar"}])
        report = report_of(data)
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(len(report["waived"]), 1)

    def test_coverage_seven(self):
        coverage = shootcal.shootcal_coverage()
        self.assertEqual(coverage["total"], 7)
        self.assertEqual(coverage["enforced"], 7)
        self.assertEqual(
            coverage["guarantees"],
            ["declared", "days", "scenes", "cast",
             "milestones", "boneyard", "captioned"])

    def test_text_and_check(self):
        plan = shootcal.shootcal_plan(bundle())
        check = shootcal.shootcal_check(plan)
        self.assertTrue(check["ok"])
        self.assertIn("SHIPS",
                      shootcal.shootcal_text(plan))

    def test_handler_measure_and_declared(self):
        handler = shootcal.HANDLERS["film.shootcal"]
        measured = handler({
            "calendar": {"name": "shootcal-demo"},
            "licence": "contract-only",
            "title": "shootcal-demo",
            "days": days(), "scenes": scenes(),
            "cast": cast(), "duration_s": 12.0,
            "captions": captions()})
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["ok"])
        self.assertEqual(measured["rendered"]["sha256"],
                         COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        self.assertTrue(declared["ok"])

    def test_handler_rejects(self):
        handler = shootcal.HANDLERS["film.shootcal"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "only"})

    def test_demo_file_hash(self):
        with open("examples/shootcal_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 272)
        body = {k: v for k, v in demo.items()
                if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(
            demo["sample_application"]["sha256"],
            COMPILE_SHA)
        self.assertEqual(
            report_sha(demo["shootcal_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["shootcal_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["shootcal_failure"]),
            BAD_SHA)


class ShootcalRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.shootcal", shootcal.HANDLERS)
        self.assertIn("film.shootcal", shootcal.INFO)
        if "film.shootcal" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 339)
            plan = core.plan(
                "تقويم تصوير أيام مشاهد تمثيل معالم "
                "shootcal shoot calendar days scenes "
                "cast milestones boneyard blackout")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.shootcal", ids)


class ShootcalExtraTests(unittest.TestCase):
    def test_caption_coverage_partial(self):
        args, _ = args_kwargs()
        out = shootcal.shootcal_compile(
            *args, captions=captions()[:1])
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.5)

    def test_numeric_milestones_and_aliases(self):
        rows = [{"id": "d1", "label": "only day",
                 "offset": 0, "general_call": 360,
                 "lunch": 720, "wrap": 1080}]
        out = shootcal.shootcal_compile(
            "alias", rows,
            [{"id": "s1", "label": "scene",
              "pages": 1, "minutes": 60,
              "cast": "ana", "day_id": "d1"}],
            [{"id": "ana", "label": "Ana"}],
            12.0, captions=captions())
        self.assertEqual(out["days"][0]["milestones"]
                         ["general_call"], "06:00")
        self.assertEqual(out["stats"]
                         ["scheduled_scenes"], 1)

    def test_boneyard_totals(self):
        rows = scenes()
        rows[5]["day"] = None
        out = shootcal.shootcal_compile(
            "shootcal-demo", days(), rows, cast(), 12.0,
            captions=captions())
        self.assertEqual(out["stats"]["boneyard_scenes"],
                         ["s6"])
        self.assertEqual(out["stats"]["boneyard_pages"],
                         3.0)

    def test_deepcopy_isolation(self):
        data = bundle()
        snapshot = copy.deepcopy(data)
        report_of(data)
        self.assertEqual(data, snapshot)


if __name__ == "__main__":
    unittest.main()
