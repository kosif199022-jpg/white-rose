"""اختبارات بوابة film.toontime (نموذج توقيت
الكرتون، run165).

جدول توقيت إثبات القلم الحي نفسه
(toontime-demo: 4 أفعال، 3 ممثلين، 168 رسمًا
مكشوفًا، 120 إطارًا محتجَزًا، مجسّات 4/4،
288 إطارًا، 12 ثانية، 24fps ‏1080x1920)؛
حقائق الإثبات معاد إنتاجها: hop عند 20 مرحلة
action موضع x368.0 y624.9، جاهز للشحن،
تعليقات 100%. التجميع d46a8809… والجيدة
3fe4d271… والسيئة ac4e27b2… (رخصة MIT
وتعليقات فارغة، خطآن) والتحذيرية
bf3344b1… (فعل drop بلا وسم) وat hop@20
‏681fc007… وSVG ‏caa181c9… والفصول
55d5284c… والبيان 81ba59c4… وتصدير JSON
‏05bdcbd6… وCSV ‏b1281683… وتقرير القلم
35b7010c… وdemo القلم baec1629… كلها مطابقة
للقلم. PNG الخام 6d93404b… وورقة القلم
المنشورة مركّبة 56d8daff….
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, toontime

GOOD_SHA = ("3fe4d2710712cf08c6d351fb1c67696cdc"
            "20dc62bccc32826fa9f9567c19ca1e")
BAD_SHA = ("ac4e27b22941729de5ee808844e7b21862f"
           "3712a7e71398685450be973c8f962")
WARN_SHA = ("bf3344b177494609cf989acc04b0112dc1"
            "b7cf2fe4a00c409ceb9062fe6e9aaa")
COMPILE_SHA = ("d46a88094c138adef6d00fd5ef1c15889"
               "bd1824d3d25ce459ccd1c4bdf601160")
AT_SHA = ("681fc0079ce8d003caeba83ccabed34b6642"
          "4bc51ecb2912a556c4a934581178")
SVG_SHA = ("caa181c9ed25d5e5b8f9d171ad2b6c76c017"
           "a83b76c81ba38e366533463fcb82")
CHAPTERS_SHA = ("55d5284cb00da80eaa42c863e12679fd"
                "c84deabaef3b92cb0179919a3bebee82")
MANIFEST_SHA = ("81ba59c4fba1553fa353fa75bf2c4e58"
                "8b44bc5c27de674da6fa464cd5818d6e")
EXPORT_JSON_SHA = ("05bdcbd6bc4830521cd68b65b181f81b"
                   "878aa76933c4904e8faeb77d774837a9")
EXPORT_CSV_SHA = ("b1281683b3addab6d221909d35b7a839"
                  "608ffa7b4b3da31fe014928d8ff69a14")
PNG_SHA = ("6d93404b8ab09d88b0cb5bad52801ae69dee"
           "1cca1ca534b8d7e3122b06bc0026")


def actions():
    return [
        {"id": "hop", "label": "Ball hop",
         "actor": "ball", "start_frame": 0,
         "end_frame": 48,
         "phases": {"anticipation": 8, "action": 24,
                    "overshoot": 6, "settle": 10},
         "exposure": "twos", "easing": "ease_out",
         "from_xy": (100, 800), "to_xy": (500, 800),
         "arc": 180, "squash": 0.35, "smear": True},
        {"id": "slide", "label": "Crate slide",
         "actor": "crate", "start_frame": 48,
         "end_frame": 120,
         "phases": {"anticipation": 12, "action": 48,
                    "overshoot": 4, "settle": 8},
         "exposure": "threes",
         "easing": "ease_in_out",
         "from_xy": (200, 900), "to_xy": (800, 900),
         "arc": 0, "squash": 0.15},
        {"id": "flutter", "label": "Flag flutter",
         "actor": "flag", "start_frame": 120,
         "end_frame": 192,
         "phases": {"anticipation": 10, "action": 40,
                    "overshoot": 10, "settle": 12},
         "exposure": "ones", "easing": "ease_in_out",
         "from_xy": (300, 400), "to_xy": (700, 420),
         "arc": 60, "squash": 0.1,
         "moving_hold": True},
        {"id": "drop", "label": "Ball drop",
         "actor": "ball", "start_frame": 192,
         "end_frame": 288,
         "phases": {"anticipation": 16, "action": 48,
                    "overshoot": 16, "settle": 16},
         "exposure": "twos", "easing": "ease_in",
         "from_xy": (500, 300), "to_xy": (500, 820),
         "arc": 0, "squash": 0.4, "smear": True}]


def probes():
    return [{"action": "hop", "frame": 4,
             "expect_phase": "anticipation"},
            {"action": "hop", "frame": 20,
             "expect_phase": "action",
             "expect_x": 368.0, "expect_y": 624.9},
            {"action": "slide", "frame": 84,
             "expect_phase": "action",
             "expect_x": 506.3, "expect_y": 900.0},
            {"action": "drop", "frame": 280,
             "expect_phase": "settle"}]


def captions():
    return [{"start_s": 0, "end_s": 6,
             "text": "the harbour wakes at dawn"},
            {"start_s": 6, "end_s": 12,
             "text": "every line tells a story"}]


def bundle(**over):
    data = {"board": {"name": "toontime-demo"},
            "licence": "contract-only",
            "title": "toontime-demo",
            "actions": actions(),
            "duration_s": 12.0,
            "probes": probes(),
            "captions": captions(), "fps": 24,
            "width": 1080, "height": 1920,
            "hold_min": 4,
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = \
            toontime.toontime_compile(
                data["title"], data["actions"],
                data["duration_s"],
                probes=data.get("probes"),
                captions=data.get("captions"),
                fps=data.get("fps", 24),
                width=data.get("width", 1080),
                height=data.get("height", 1920),
                hold_min=data.get("hold_min", 4))
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    return (("toontime-demo", actions(), 12.0),
            {"probes": probes(),
             "captions": captions(), "fps": 24,
             "width": 1080, "height": 1920,
             "hold_min": 4})


def report_of(data):
    return toontime.toontime_report(
        toontime.toontime_plan(data))


def codes_of(data):
    return {f["code"] for f in
            toontime.toontime_check(
                toontime.toontime_plan(
                    data))["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class ToontimeCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = toontime.toontime_compile(
            *args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["actions"], 4)
        self.assertEqual(st["actors"], 3)
        self.assertEqual(st["drawings"], 168)
        self.assertEqual(st["held_frames"], 120)
        self.assertEqual(st["probes_passed"], 4)
        self.assertEqual(st["total_frames"], 288)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertTrue(st["ship_ready"])

    def test_phase_totals_and_rollups(self):
        args, kwargs = args_kwargs()
        out = toontime.toontime_compile(
            *args, **kwargs)
        st = out["stats"]
        self.assertEqual(st["phase_totals"], {
            "anticipation": 46, "action": 160,
            "overshoot": 36, "settle": 46})
        self.assertEqual(st["exposure_mix"], {
            "ones": 1, "twos": 2, "threes": 1})
        self.assertEqual(
            st["actor_rollup"]["ball"]["drawings"],
            72)
        self.assertEqual(
            st["actor_rollup"]["flag"]["held_frames"],
            0)

    def test_at_hop_20_state(self):
        args, kwargs = args_kwargs()
        hit = toontime.toontime_at(
            *args, 20, **kwargs)
        self.assertEqual(report_sha(hit), AT_SHA)
        self.assertEqual(hit["active_count"], 1)
        row = hit["active"][0]
        self.assertEqual(row["action"], "hop")
        self.assertEqual(row["phase"], "action")
        self.assertAlmostEqual(row["x"], 368.0,
                               places=1)
        self.assertAlmostEqual(row["y"], 624.9,
                               places=1)

    def test_at_pure_and_held(self):
        args, kwargs = args_kwargs()
        first = toontime.toontime_at(
            *args, 21, **kwargs)
        toontime.toontime_at(*args, 84, **kwargs)
        again = toontime.toontime_at(
            *args, 21, **kwargs)
        self.assertEqual(first, again)
        self.assertEqual(
            first["active"][0]["held_frame"], 20)
        self.assertFalse(
            first["active"][0]["is_exposed"])

    def test_at_outside_refused(self):
        args, kwargs = args_kwargs()
        for frame in (-1, 288, 999, "soon"):
            with self.assertRaises(ValueError):
                toontime.toontime_at(
                    *args, frame, **kwargs)

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            toontime.toontime_compile(
                "", actions(), 12.0)
        with self.assertRaises(ValueError):
            toontime.toontime_compile(
                "t", actions(), -1)
        with self.assertRaises(ValueError):
            toontime.toontime_compile(
                "t", "nope", 12.0)
        with self.assertRaises(ValueError):
            toontime.toontime_compile(
                "t", actions(), "soon")

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            toontime.toontime_svg_text(
                *args, **kwargs)), SVG_SHA)
        self.assertEqual(text_sha(
            toontime.toontime_chapters_text(
                *args, **kwargs)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            toontime.toontime_manifest_text(
                *args, **kwargs)), MANIFEST_SHA)
        self.assertEqual(text_sha(
            toontime.toontime_export_json_text(
                *args, **kwargs)), EXPORT_JSON_SHA)
        self.assertEqual(text_sha(
            toontime.toontime_export_csv_text(
                *args, **kwargs)), EXPORT_CSV_SHA)

    def test_export_sheet_contents(self):
        args, kwargs = args_kwargs()
        payload = json.loads(
            toontime.toontime_export_json_text(
                *args, **kwargs))
        self.assertEqual(payload["sha256"],
                         COMPILE_SHA)
        csv_text = toontime.toontime_export_csv_text(
            *args, **kwargs)
        self.assertIn(
            "hop,Ball hop,ball,0,48,twos,ease_out,"
            "24,24", csv_text)
        chapters = toontime.toontime_chapters_text(
            *args, **kwargs)
        self.assertIn("probe hop@20", chapters)
        manifest = toontime.toontime_manifest_text(
            *args, **kwargs)
        self.assertIn("phase-bad none", manifest)

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = toontime.toontime_png_bytes(
            *args, **kwargs)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)


class ToontimeGateTests(unittest.TestCase):
    def test_good_report(self):
        report = report_of(bundle())
        self.assertEqual(report_sha(report), GOOD_SHA)
        self.assertTrue(report["toontime_ready"])
        self.assertEqual(report["errors"], 0)

    def test_bad_report(self):
        report = report_of(bundle(
            licence="MIT", captions=[]))
        self.assertEqual(report_sha(report), BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(set(report["by_code"]), {
            "toontime-licence",
            "toontime-caption-coverage"})

    def test_warn_report(self):
        rows = actions()
        rows[-1]["label"] = ""
        report = report_of(bundle(actions=rows))
        self.assertEqual(report_sha(report), WARN_SHA)
        self.assertEqual(report["warnings"], 1)
        self.assertTrue(report["toontime_ready"])

    def test_phase_sum_and_overlap_block(self):
        rows = actions()
        rows[0]["phases"]["settle"] = 9
        self.assertIn("toontime-phase-sum",
                      codes_of(bundle(actions=rows)))
        rows = actions()
        rows[3]["start_frame"] = 40
        rows[3]["end_frame"] = 136
        self.assertIn("toontime-overlap",
                      codes_of(bundle(actions=rows)))

    def test_probe_mismatch_and_unknown_block(self):
        bad = [{"action": "hop", "frame": 20,
                "expect_phase": "settle"}]
        self.assertIn("toontime-probe-mismatch",
                      codes_of(bundle(probes=bad)))
        unknown = [{"action": "z9", "frame": 20,
                    "expect_phase": "action"}]
        self.assertIn("toontime-unknown-ref",
                      codes_of(bundle(probes=unknown)))

    def test_duplicate_and_outside_block(self):
        rows = actions()
        rows.append(dict(rows[1]))
        self.assertIn("toontime-duplicate-id",
                      codes_of(bundle(actions=rows)))
        rows = actions()
        rows[3]["end_frame"] = 400
        rows[3]["phases"]["settle"] = 128
        self.assertIn("toontime-outside",
                      codes_of(bundle(actions=rows)))

    def test_bad_item_and_format_block(self):
        rows = actions()
        rows[0]["squash"] = 9
        self.assertIn("toontime-bad-input",
                      codes_of(bundle(actions=rows)))
        rows = actions()
        rows[0]["exposure"] = "fours"
        self.assertIn("toontime-bad-input",
                      codes_of(bundle(actions=rows)))
        rows = actions()
        rows[0]["easing"] = "bounce"
        self.assertIn("toontime-bad-input",
                      codes_of(bundle(actions=rows)))
        self.assertIn("toontime-format",
                      codes_of(bundle(fps=0)))
        self.assertIn("toontime-empty",
                      codes_of(bundle(actions=[])))

    def test_warnings(self):
        rows = actions()
        rows[1]["label"] = "Ball hop"
        self.assertIn("toontime-duplicate-label",
                      codes_of(bundle(actions=rows)))
        rows = actions()
        rows[0]["phases"] = {
            "anticipation": 0, "action": 32,
            "overshoot": 6, "settle": 10}
        self.assertIn("toontime-no-anticipation",
                      codes_of(bundle(actions=rows)))
        rows = actions()
        rows[0]["phases"] = {
            "anticipation": 8, "action": 31,
            "overshoot": 6, "settle": 3}
        self.assertIn("toontime-short-settle",
                      codes_of(bundle(actions=rows)))

    def test_timeline_and_fast_caption(self):
        caps = [{"start_s": 0, "end_s": 13,
                 "text": "one two three four five six "
                         "seven eight nine ten eleven "
                         "twelve thirteen fourteen "
                         "fifteen sixteen " * 4}]
        codes = codes_of(bundle(captions=caps))
        self.assertIn("toontime-timeline-outside",
                      codes)
        self.assertIn("toontime-fast-caption",
                      codes)

    def test_board_and_status_block(self):
        self.assertIn(
            "toontime-board-undeclared",
            codes_of(bundle(board={})))
        self.assertIn(
            "toontime-output-failed",
            codes_of(bundle(status="failed")))
        self.assertIn(
            "toontime-status-unknown",
            codes_of(bundle(status="maybe")))

    def test_invalid_input_blocks(self):
        self.assertIn(
            "toontime-invalid-input",
            codes_of(bundle(actions="nope")))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        self.assertIn(
            "toontime-rendered-mismatch",
            codes_of(data))

    def test_waiver_exact_code(self):
        data = bundle(licence="MIT")
        data["accepted"] = [{
            "code": "toontime-licence",
            "reason": "owner accepted"}]
        report = report_of(data)
        self.assertEqual(report["errors"], 0)
        self.assertEqual(len(report["waived"]), 1)

    def test_coverage_seven(self):
        cov = toontime.toontime_coverage()
        self.assertEqual(cov["total"], 7)
        self.assertEqual(cov["enforced"], 7)
        self.assertEqual(cov["guarantees"], [
            "declared", "actions", "phases",
            "exposure", "spacing", "overlap",
            "exports"])

    def test_text_and_check(self):
        plan = toontime.toontime_plan(bundle())
        text = toontime.toontime_text(plan)
        self.assertIn("toontime_ready=True", text)
        check = toontime.toontime_check(plan)
        self.assertTrue(check["ok"])


class ToontimeHandlerTests(unittest.TestCase):
    def test_handler_measure_and_declared(self):
        handler = toontime.HANDLERS["film.toontime"]
        measured = handler({
            "board": {"name": "toontime-demo"},
            "licence": "contract-only",
            "title": "toontime-demo",
            "actions": actions(),
            "duration_s": 12.0,
            "probes": probes(),
            "captions": captions()})
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["toontime_ready"])
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        self.assertEqual(declared["capability"],
                         "film.toontime")

    def test_handler_rejects(self):
        handler = toontime.HANDLERS["film.toontime"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})

    def test_demo_file_hash(self):
        with open("examples/toontime_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 287)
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
            report_sha(demo["toontime_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["toontime_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["toontime_failure"]),
            BAD_SHA)


class ToontimeRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.toontime",
                      toontime.HANDLERS)
        self.assertIn("film.toontime",
                      toontime.INFO)
        if "film.toontime" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 369)
            plan = core.plan(
                "توقيت كرتون جدول مراحل ترقب تجاوز "
                "استقرار تعريض مسافات قوس انضغاط "
                "ممثل toontime cartoon timing chart "
                "anticipation overshoot settle "
                "exposure easing spacing arc squash "
                "probe")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.toontime", ids)


class ToontimeExtraTests(unittest.TestCase):
    def test_caption_coverage_partial(self):
        args, kwargs = args_kwargs()
        kwargs["captions"] = captions()[:1]
        out = toontime.toontime_compile(
            *args, **kwargs)
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.5)

    def test_exposure_numeric_aliases(self):
        rows = actions()
        rows[0]["exposure"] = 2
        rows[1]["exposure"] = 3
        rows[2]["exposure"] = 1
        rows[3]["exposure"] = 2
        args, kwargs = args_kwargs()
        out = toontime.toontime_compile(
            args[0], rows, args[2], **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)

    def test_no_captions_zero_coverage(self):
        args, kwargs = args_kwargs()
        kwargs["captions"] = []
        out = toontime.toontime_compile(
            *args, **kwargs)
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.0)

    def test_no_probes(self):
        args, kwargs = args_kwargs()
        kwargs["probes"] = []
        out = toontime.toontime_compile(
            *args, **kwargs)
        self.assertEqual(out["stats"]["probes"], 0)
        self.assertTrue(out["stats"]["ship_ready"])

    def test_deepcopy_isolation(self):
        rows = actions()
        snapshot = copy.deepcopy(rows)
        toontime.toontime_compile(
            "toontime-demo", rows, 12.0,
            probes=probes(), captions=captions())
        self.assertEqual(rows, snapshot)

    def test_linear_easing_midpoint(self):
        rows = [{"id": "a", "label": "A",
                 "actor": "x", "start_frame": 0,
                 "end_frame": 24,
                 "phases": {"anticipation": 4,
                            "action": 12,
                            "overshoot": 4,
                            "settle": 4},
                 "exposure": "ones",
                 "easing": "linear",
                 "from_xy": (0, 0),
                 "to_xy": (230, 0),
                 "arc": 0, "squash": 0.2}]
        hit = toontime.toontime_at(
            "t", rows, 1.0, 12)
        self.assertAlmostEqual(
            hit["active"][0]["x"], 120.0, places=1)

    def test_squash_capped_by_declared(self):
        args, kwargs = args_kwargs()
        hit = toontime.toontime_at(
            *args, 20, **kwargs)
        self.assertLessEqual(
            hit["active"][0]["squash"], 0.35)

    def test_status_unknown_blocks(self):
        self.assertIn(
            "toontime-status-unknown",
            codes_of(bundle(status="shipped")))


if __name__ == "__main__":
    unittest.main()
