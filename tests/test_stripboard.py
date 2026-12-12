"""اختبارات بوابة film.stripboard (لوحة الشرائط،
run143).

مشاهد وأيام وشرائط وتمثيل وتعليقات إثبات القلم
الحي نفسها (schedule-demo: 6 مشاهد، 3 أيام،
6 شرائط، 3 تمثيل، 6 ثوانٍ عند 24fps)؛ حقائق
الإثبات معاد إنتاجها: 12 صفحة، 19 ساعة،
حركتا شركة، انعطاف أدنى 15 ساعة، تعليقات
100%، at(day_index=1) يوم d2. التجميع
1ecf9c54… والجيدة 31e96d70… والسيئة 6de32a97…
(رخصة MIT وتعليقات فارغة، خطآن) والتحذيرية
f934afac… (مشاهد بلا عناوين) وat(1) 5e5c843c…
وat(2.5) 12308234… وSVG 6d7f635d… والفصول
3c941254… والبيان 2b324f1e… وجدول JSON
9f4321f0… وCSV 9970c3d3… كلها مطابقة للقلم.
PNG الخام 6f26a1b1… وورقة القلم المنشورة
مركّبة.
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, stripboard

GOOD_SHA = ("31e96d709f69ad125466f47b0728334a492c2ed"
            "4ae990eda639a1adc349a4ed3")
BAD_SHA = ("6de32a97f1001123fc457c59053a516926e514"
           "edf804ab414a476a8c273e8c7e")
WARN_SHA = ("f934afac67e06f31663b216402eaaf6283e855"
            "6bfa4fc0858dc9c7b7182d8d4c")
COMPILE_SHA = ("1ecf9c549dce48fbec9274173f3863bab4ca2"
               "61869ba2fbca266c4b7127ef0e7")
AT1_SHA = ("5e5c843ceb604a235765ce5b8ecf3fff3470d1c"
           "a2cad697e4c7a2dcddb5f2d07")
AT25_SHA = ("123082341892cd3b4c4dde4485b109d972ce48"
            "0984d6eebab434199f2e18909f")
SVG_SHA = ("6d7f635d9336c6146f0853d71f0800b3cfb8e21fe"
           "60e4228b3007cf0ca7011f0")
CHAPTERS_SHA = ("3c94125473f75fd31efb610482b40a5473e85"
                "07102cce54fe260bf19aefb9455")
MANIFEST_SHA = ("2b324f1e2fa0763a4ea3d63d774de1d70955a"
                "68c3cf6b2fa68379c95638e57f9")
DOD_JSON_SHA = ("9f4321f090d1866ae12ffe935a210eb37e85"
                "03bc1ecef194fff49894b0baa186")
DOD_CSV_SHA = ("9970c3d34068bbff36ed54448b550250d572e5"
               "0d6012c3a248372d6baccee48a")
PNG_SHA = ("6f26a1b12886ed3ab9e4671a193f3536d3fb2be91"
           "99e1fb58f7a6b784c298136")


def scenes():
    return [
        {"id": "sc1", "label": "kitchen arrival",
         "location": "house", "int_ext": "INT",
         "day_night": "DAY", "pages_eighths": 16,
         "cast": ["lead", "partner"], "est_hours": 3},
        {"id": "sc2", "label": "house search",
         "location": "house", "int_ext": "INT",
         "day_night": "DAY", "pages_eighths": 12,
         "cast": ["lead"], "est_hours": 2},
        {"id": "sc3", "label": "street chase",
         "location": "street", "int_ext": "EXT",
         "day_night": "DAY", "pages_eighths": 20,
         "cast": ["lead", "support"], "est_hours": 4},
        {"id": "sc4", "label": "street meeting",
         "location": "street", "int_ext": "EXT",
         "day_night": "NIGHT", "pages_eighths": 8,
         "cast": ["partner", "support"], "est_hours": 2},
        {"id": "sc5", "label": "office reveal",
         "location": "office", "int_ext": "INT",
         "day_night": "DAY", "pages_eighths": 24,
         "cast": ["lead", "partner", "support"],
         "est_hours": 5},
        {"id": "sc6", "label": "office farewell",
         "location": "office", "int_ext": "INT",
         "day_night": "NIGHT", "pages_eighths": 16,
         "cast": ["lead", "partner"], "est_hours": 3}]


def days():
    return [
        {"id": "d1", "label": "day one",
         "capacity_hours": 10, "start_hour": 7},
        {"id": "d2", "label": "day two",
         "capacity_hours": 10, "start_hour": 7},
        {"id": "d3", "label": "day three",
         "capacity_hours": 8, "start_hour": 8}]


def strips():
    return [
        {"scene": "sc1", "day": "d1", "sequence": 1},
        {"scene": "sc2", "day": "d1", "sequence": 2},
        {"scene": "sc3", "day": "d1", "sequence": 3},
        {"scene": "sc4", "day": "d2", "sequence": 1},
        {"scene": "sc5", "day": "d2", "sequence": 2},
        {"scene": "sc6", "day": "d3", "sequence": 1}]


def cast():
    return [
        {"id": "lead", "label": "lead role"},
        {"id": "partner", "label": "partner role"},
        {"id": "support", "label": "support role"}]


def captions():
    return [{"start_s": 0, "end_s": 3,
             "text": "the schedule opens at house"},
            {"start_s": 3, "end_s": 6,
             "text": "then office farewell closes"}]


def bundle(**over):
    data = {"board": {"name": "schedule-demo"},
            "licence": "contract-only",
            "title": "schedule-demo",
            "scenes": scenes(), "days": days(),
            "strips": strips(),
            "duration_s": 6.0, "fps": 24,
            "cast": cast(), "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = \
            stripboard.stripboard_compile(
                data["title"], data["scenes"],
                data["days"], data["strips"],
                data["duration_s"],
                fps=data["fps"], cast=data["cast"],
                captions=data["captions"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    return (("schedule-demo", scenes(), days(),
             strips(), 6.0),
            {"fps": 24, "cast": cast(),
             "captions": captions()})


def report_of(data):
    return stripboard.stripboard_report(
        stripboard.stripboard_plan(data))


def codes_of(data):
    return {f["code"] for f in
            stripboard.stripboard_check(
                stripboard.stripboard_plan(data))
            ["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class StripboardCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        req = stripboard.stripboard_compile(
            *args, **kwargs)
        self.assertEqual(req["sha256"], COMPILE_SHA)
        st = req["stats"]
        self.assertEqual(
            (st["scenes"], st["days"], st["strips"],
             st["cast"], st["total_frames"]),
            (6, 3, 6, 3, 144))
        self.assertEqual(st["total_pages"], 12.0)
        self.assertEqual(st["total_hours"], 19.0)
        self.assertEqual(st["company_moves"], 2)
        self.assertEqual(st["min_turnaround"], 15.0)
        self.assertEqual(st["caption_coverage"], 1.0)

    def test_day_and_dod_rows(self):
        args, kwargs = args_kwargs()
        req = stripboard.stripboard_compile(
            *args, **kwargs)
        self.assertEqual(req["days"][0]["scenes"],
                         ["sc1", "sc2", "sc3"])
        self.assertEqual(req["days"][0]["pages"], 6.0)
        self.assertEqual(req["days"][0]["moves"], 1)
        self.assertEqual(req["days"][0]["wrap_hour"], 16.0)
        lead = req["dod"][0]
        self.assertEqual(
            (lead["work_days"], lead["hold_days"],
             lead["span_days"]), (3, 0, 3))
        self.assertEqual(req["dod"][2]["last_day"], "d2")
        self.assertEqual(req["scenes"][0]["scheduled_day"],
                         "d1")

    def test_at_lookup(self):
        args, kwargs = args_kwargs()
        hit = stripboard.stripboard_at(
            *args, day_index=1, **kwargs)
        self.assertEqual(hit["day"], "d2")
        self.assertEqual(hit["scenes"], ["sc4", "sc5"])
        self.assertEqual(report_sha(hit), AT1_SHA)
        timed = stripboard.stripboard_at(
            *args, time_s=2.5, **kwargs)
        self.assertEqual(timed["day"], "d2")
        self.assertEqual(report_sha(timed), AT25_SHA)

    def test_at_range(self):
        args, kwargs = args_kwargs()
        for bad in ({"day_index": 3}, {"day_index": -1},
                    {"time_s": 6.1}, {"time_s": -1}, {},
                    {"day_index": 1, "time_s": 2.5}):
            with self.assertRaises(ValueError):
                stripboard.stripboard_at(
                    *args, **bad, **kwargs)

    def test_cast_derived_when_undeclared(self):
        args, kwargs = args_kwargs()
        req = stripboard.stripboard_compile(
            *args, fps=24, captions=captions())
        self.assertEqual(
            [c["id"] for c in req["cast"]],
            ["lead", "partner", "support"])

    def test_structural_refusals(self):
        args, kwargs = args_kwargs()
        for bad in (("",) + args[1:],
                    args[:4] + (0,)):
            with self.assertRaises(ValueError):
                stripboard.stripboard_compile(
                    *bad, **kwargs)
        with self.assertRaises(ValueError):
            stripboard.stripboard_compile(
                *args, fps=0, cast=cast(),
                captions=captions())
        with self.assertRaises(ValueError):
            stripboard.stripboard_compile(
                "t", "x", days(), strips(), 6.0)
        rows = scenes()
        rows[0]["pages_eighths"] = "16"
        with self.assertRaises(ValueError):
            stripboard.stripboard_compile(
                "t", rows, days(), strips(), 6.0)

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            stripboard.stripboard_svg_text(
                *args, **kwargs)), SVG_SHA)
        self.assertEqual(text_sha(
            stripboard.stripboard_chapters_text(
                *args, **kwargs)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            stripboard.stripboard_manifest_text(
                *args, **kwargs)), MANIFEST_SHA)

    def test_dod_contents(self):
        args, kwargs = args_kwargs()
        dod = stripboard.stripboard_dod_json_text(
            *args, **kwargs)
        self.assertEqual(text_sha(dod), DOD_JSON_SHA)
        payload = json.loads(dod)
        self.assertEqual(payload["total_pages"], 12.0)
        self.assertEqual(len(payload["days"]), 3)
        csv_text = stripboard.stripboard_dod_csv_text(
            *args, **kwargs)
        self.assertEqual(text_sha(csv_text), DOD_CSV_SHA)
        self.assertIn("lead,lead role,d1,d3,3,0,3,5",
                      csv_text)

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = stripboard.stripboard_png_bytes(
            *args, **kwargs)
        self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)


class StripboardGateTests(unittest.TestCase):
    def test_good_report(self):
        report = report_of(bundle())
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report_sha(report), GOOD_SHA)

    def test_bad_report(self):
        report = report_of(bundle(licence="MIT",
                                  captions=[]))
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            set(report["by_code"]),
            {"stripboard-licence",
             "stripboard-caption-coverage"})
        self.assertEqual(report_sha(report), BAD_SHA)

    def test_warn_report(self):
        rows = [dict(s, label="") for s in scenes()]
        report = report_of(bundle(scenes=rows))
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report_sha(report), WARN_SHA)

    def test_unknown_ref_blocks(self):
        rows = strips()
        rows[0]["scene"] = "ghost"
        self.assertIn("stripboard-unknown-ref",
                      codes_of(bundle(strips=rows)))

    def test_bad_scene_blocks(self):
        rows = scenes()
        rows[0]["pages_eighths"] = 0
        self.assertIn("stripboard-bad-scene",
                      codes_of(bundle(scenes=rows)))

    def test_bad_day_blocks(self):
        rows = days()
        rows[0]["capacity_hours"] = 0
        self.assertIn("stripboard-bad-day",
                      codes_of(bundle(days=rows)))

    def test_over_capacity_blocks(self):
        rows = days()
        rows[0]["capacity_hours"] = 8
        self.assertIn("stripboard-over-capacity",
                      codes_of(bundle(days=rows)))

    def test_turnaround_blocks(self):
        rows = days()
        rows[1]["start_hour"] = 2
        self.assertIn("stripboard-turnaround",
                      codes_of(bundle(days=rows)))

    def test_unscheduled_and_double_blocks(self):
        rows = strips()
        rows[5] = {"scene": "sc1", "day": "d3",
                   "sequence": 1}
        codes = codes_of(bundle(strips=rows))
        self.assertIn("stripboard-double-scheduled", codes)
        self.assertIn("stripboard-unscheduled", codes)

    def test_duplicate_and_empty_blocks(self):
        rows = scenes()
        rows[1]["id"] = "sc1"
        self.assertIn("stripboard-duplicate-id",
                      codes_of(bundle(scenes=rows)))
        self.assertIn(
            "stripboard-empty-schedule",
            codes_of(bundle(scenes=[], days=[],
                            strips=[])))

    def test_timeline_outside_blocks(self):
        caps = [{"start_s": 0, "end_s": 9,
                 "text": "schedule runs long"}]
        self.assertIn("stripboard-timeline-outside",
                      codes_of(bundle(captions=caps)))

    def test_warn_hold_and_unused(self):
        members = cast()
        members.append({"id": "extra",
                        "label": "extra role"})
        rows = scenes()
        rows[3]["cast"] = ["partner"]
        rows[4]["cast"] = ["lead", "partner"]
        self.assertIn(
            "stripboard-unused",
            codes_of(bundle(scenes=rows, cast=members)))
        rows[5]["cast"] = ["lead", "partner", "support"]
        self.assertIn("stripboard-long-hold",
                      codes_of(bundle(scenes=rows)))

    def test_warn_night_and_labels(self):
        rows = scenes()
        rows[4]["day_night"] = "NIGHT"
        rows[1]["label"] = rows[0]["label"]
        codes = codes_of(bundle(scenes=rows))
        self.assertIn("stripboard-night-heavy", codes)
        self.assertIn("stripboard-duplicate-label", codes)

    def test_fast_caption_warns(self):
        caps = [{"start_s": 0, "end_s": 1,
                 "text": "one two three four five six"},
                {"start_s": 1, "end_s": 6,
                 "text": "office farewell"}]
        self.assertIn("stripboard-fast-caption",
                      codes_of(bundle(captions=caps)))

    def test_board_and_status_block(self):
        self.assertIn("stripboard-board-undeclared",
                      codes_of(bundle(board={})))
        self.assertIn("stripboard-output-failed",
                      codes_of(bundle(status="failed")))
        self.assertIn("stripboard-status-unknown",
                      codes_of(bundle(status="shipped")))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        self.assertIn("stripboard-rendered-mismatch",
                      codes_of(data))

    def test_waiver_exact_code(self):
        data = bundle(licence="MIT")
        data["accepted"] = [{
            "code": "stripboard-licence",
            "reason": "owner accepted contract wording"}]
        report = report_of(data)
        self.assertEqual(report["errors"], 0)
        self.assertEqual(len(report["waived"]), 1)

    def test_coverage_seven(self):
        cov = stripboard.stripboard_coverage()
        self.assertEqual(cov["total"], 7)
        self.assertEqual(cov["enforced"], 7)
        self.assertEqual(cov["guarantees"], [
            "declared", "scenes", "days", "strips",
            "turnaround", "dod", "captioned"])

    def test_text_and_check(self):
        plan = stripboard.stripboard_plan(bundle())
        check = stripboard.stripboard_check(plan)
        self.assertTrue(check["ok"])
        self.assertIn(
            "SHIPS",
            stripboard.stripboard_text(plan))

    def test_handler_measure_and_declared(self):
        out = stripboard.HANDLERS["film.stripboard"](
            {"board": {"name": "schedule-demo"},
             "licence": "contract-only",
             "title": "schedule-demo",
             "scenes": scenes(), "days": days(),
             "strips": strips(),
             "duration_s": 6.0, "fps": 24,
             "cast": cast(), "captions": captions()})
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["ok"])
        self.assertEqual(out["rendered"]["sha256"],
                         COMPILE_SHA)
        out = stripboard.HANDLERS["film.stripboard"](
            bundle())
        self.assertEqual(out["mode"], "declared")

    def test_handler_rejects(self):
        with self.assertRaises(ValueError):
            stripboard.HANDLERS["film.stripboard"]("x")
        with self.assertRaises(ValueError):
            stripboard.HANDLERS["film.stripboard"](
                {"title": "only"})

    def test_demo_file_hash(self):
        with open("examples/stripboard_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 265)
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
            report_sha(demo["stripboard_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["stripboard_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["stripboard_failure"]),
            BAD_SHA)


class StripboardRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.stripboard",
                      stripboard.HANDLERS)
        self.assertIn("film.stripboard",
                      stripboard.INFO)
        if "film.stripboard" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 295)
            plan = core.plan(
                "لوحة شرائط جدول تصوير مشاهد أيام "
                "stripboard schedule scenes days "
                "strips turnaround dod")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.stripboard", ids)


class StripboardExtraTests(unittest.TestCase):
    def test_caption_coverage_partial(self):
        args, _ = args_kwargs()
        out = stripboard.stripboard_compile(
            *args, cast=cast(),
            captions=captions()[:1])
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.5)

    def test_tight_and_empty_day_warn(self):
        rows = days()
        rows.append({"id": "d4", "label": "day four",
                     "capacity_hours": 10,
                     "start_hour": 8})
        rows[0]["capacity_hours"] = 9.5
        codes = codes_of(bundle(days=rows))
        self.assertIn("stripboard-tight-capacity", codes)
        self.assertIn("stripboard-empty-day", codes)

    def test_company_move_heavy_warns(self):
        rows = scenes()
        rows[1]["location"] = "office"
        rows[2]["location"] = "house"
        rows[3]["location"] = "street"
        day_rows = days()
        day_rows[0]["capacity_hours"] = 12
        strip_rows = strips()
        strip_rows[3] = {"scene": "sc4", "day": "d1",
                         "sequence": 4}
        self.assertIn(
            "stripboard-company-move",
            codes_of(bundle(scenes=rows, days=day_rows,
                            strips=strip_rows)))

    def test_duplicate_sequence_bad_day(self):
        rows = strips()
        rows[1]["sequence"] = 1
        self.assertIn("stripboard-bad-day",
                      codes_of(bundle(strips=rows)))

    def test_deepcopy_isolation(self):
        data = bundle()
        snapshot = copy.deepcopy(data)
        report_of(data)
        self.assertEqual(data, snapshot)


if __name__ == "__main__":
    unittest.main()
