"""اختبارات بوابة film.narrsync (مزامنة السرد
مع الصورة، run 122).

سطور ومشاهد وتعليقات إثبات القلم الحي نفسها
(عرض فجر: تحية وخطوات وختام على مشهدي مكتب
وباب)؛ قاموس التجميع وهاشه والتقارير الجيدة
والسيئة والتحذيرية وSVG والفصول والبيان معاد
إنتاجها حرفيًا: التجميع 5dfaa7e0… والجيدة
d770b148… والسيئة bce85e49… (رخصة MIT وفتحة
l3 حتى 9.5، خطآن وتحذير إعادة توقيت، حقائق
48776701…) والتحذيرية 916098dc… (سطور بلا
عناوين، حقائق ca49b6fe…). PNG الخام
0269b4bb… وورقة القلم المنشورة مركّبة.
"""
import hashlib
import json
import unittest

from white_rose import core, narrsync

PEN_GOOD_SHA = ("d770b148e79101bdc5002560016d978"
                "cea72f689a83526f153d50b82be95b03c")
PEN_BAD_SHA = ("bce85e497649364023fe8b36fe42f3d2"
               "7943b272e095a24f41f305d0f0441032")
PEN_WARN_SHA = ("916098dc26fba56295b9e4d0c77366ef"
                "a1f26253d391175b20e82c4134c3ecc1")
PEN_COMPILE_SHA = ("5dfaa7e08862d6b8ce33710ae0215"
                   "087f73e94516106bb1f56ceca9690e99716")
PEN_BAD_FACTS_SHA = ("4877670117952bad01c28476603b"
                     "30af04fd835416117a820d01b0d2dd1de957")
PEN_WARN_FACTS_SHA = ("ca49b6fe779e506fc18fb16db78"
                      "c0f32de7899a27b6ad475a84dececb44606ae")
PEN_SVG_SHA = ("6a926c1fc19f25a4beefcaf80e85cc623"
               "5e79a648c93689b1e9f49469797109e")
PEN_CHAPTERS_SHA = ("6645083b76c05e6a7902ee92769ef"
                    "9c50ed4cdd81a25a80b84db15a543a15ff6")
PEN_MANIFEST_SHA = ("33c5aad7a48d49912c6a789dba1f1"
                    "c4ebec6303861ad2d142fc8c893135d7f57")
PNG_SHA = ("0269b4bbbc3c6603a8a94d8284fd6d682a16"
           "292a8008e3f157fcbf1b48f423ac")


def lines():
    return [{"id": "l1", "label": "greet",
             "text": "Good morning friend",
             "scene": "sc1", "voice": "narrator",
             "slot_start_s": 0, "slot_end_s": 3,
             "take_s": 2.8, "job_s": 4},
            {"id": "l2", "label": "steps",
             "text": "Learn three steps",
             "scene": "sc1", "voice": "narrator",
             "slot_start_s": 3, "slot_end_s": 5.5,
             "take_s": 2.4, "job_s": 6},
            {"id": "l3", "label": "close",
             "text": "See you tomorrow",
             "scene": "sc2", "voice": "narrator",
             "slot_start_s": 5.5, "slot_end_s": 8,
             "take_s": 2.3, "job_s": 2}]


def scenes():
    return [{"id": "sc1", "start_s": 0,
             "end_s": 5.5, "label": "desk"},
            {"id": "sc2", "start_s": 5.5,
             "end_s": 8, "label": "door"}]


def captions():
    return [{"start_s": 0, "end_s": 4,
             "text": "good morning friend"},
            {"start_s": 4, "end_s": 8,
             "text": "learn steps see you"}]


def bundle(**over):
    data = {"board": {"name": "dawn-demo"},
            "licence": "contract-only",
            "title": "dawn-demo",
            "lines": lines(), "scenes": scenes(),
            "duration_s": 8.0,
            "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = narrsync.narrsync_compile(
            data["title"], data["lines"],
            data["scenes"], data["duration_s"],
            captions=data["captions"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class NarrsyncCompileTests(unittest.TestCase):
    def compile(self, ln=None, sc=None, **kw):
        kw.setdefault("captions", captions())
        return narrsync.narrsync_compile(
            "dawn-demo",
            lines() if ln is None else ln,
            scenes() if sc is None else sc,
            8.0, **kw)

    def test_pen_compile_sha(self):
        self.assertEqual(self.compile()["sha256"],
                         PEN_COMPILE_SHA)

    def test_stats(self):
        st = self.compile()["stats"]
        self.assertEqual(
            (st["lines"], st["scenes"],
             st["captions"]), (3, 2, 2))
        self.assertEqual(st["voices"], ["narrator"])
        self.assertEqual(st["max_drift_s"], 0.0)
        self.assertEqual(st["slot_coverage"], 1.0)
        self.assertEqual(st["placed_coverage"], 0.9375)
        self.assertEqual(st["caption_coverage"], 1.0)

    def test_line_measurement(self):
        row = self.compile()["lines"][1]
        self.assertEqual(row["fit_ratio"], 0.96)
        self.assertEqual(row["retime"], 0.041667)
        self.assertEqual(
            (row["placed_start_s"],
             row["placed_end_s"]), (3.0, 5.4))
        self.assertEqual(row["scene_overflow_s"], 0.0)
        self.assertEqual(row["cps"], 6.8)

    def test_schedule_measurement(self):
        out = self.compile()
        self.assertEqual(
            [(j["line"], j["worker"]) for j
             in out["schedule"]],
            [("l1", 0), ("l2", 1), ("l3", 0)])
        st = out["stats"]
        self.assertEqual(st["serial_job_s"], 12.0)
        self.assertEqual(st["makespan_s"], 6.0)
        self.assertEqual(st["speedup"], 2.0)
        self.assertEqual(st["worker_loads_s"],
                         [6.0, 6.0])

    def test_drift_placement(self):
        ln = lines()
        ln[0] = dict(ln[0], take_s=3.4)
        out = self.compile(ln=ln)
        row = out["lines"][1]
        self.assertEqual(row["placed_start_s"], 3.48)
        self.assertEqual(row["drift_s"], 0.48)
        self.assertEqual(
            out["stats"]["scene_overflow"], ["l2", "l3"])

    def test_at_line(self):
        hit = narrsync.narrsync_at(
            "dawn-demo", lines(), scenes(), 8.0, 4.0,
            captions=captions())
        self.assertEqual(
            (hit["line"], hit["scene"]), ("l2", "sc1"))
        self.assertEqual(hit["fit_ratio"], 0.96)
        gap = narrsync.narrsync_at(
            "dawn-demo", lines(), scenes(), 8.0, 2.9,
            captions=captions())
        self.assertIsNone(gap["line"])

    def test_at_out_of_range(self):
        for bad_t in (8.0, -1.0):
            with self.assertRaises(ValueError):
                narrsync.narrsync_at(
                    "dawn-demo", lines(), scenes(),
                    8.0, bad_t, captions=captions())

    def test_missing_unknown_empty_stats(self):
        ln = lines()
        ln[0] = dict(ln[0], take_s=None, text="")
        ln[1] = dict(ln[1], scene="nope")
        st = self.compile(ln=ln)["stats"]
        self.assertEqual(st["missing_take"], ["l1"])
        self.assertEqual(st["unknown_scene"], ["l2"])
        self.assertEqual(st["empty_text"], ["l1"])

    def test_retime_fast_voice_stats(self):
        ln = lines()
        ln[0] = dict(ln[0], take_s=1.0,
                     text="x" * 90, voice="guest")
        st = self.compile(ln=ln)["stats"]
        self.assertIn("l1", st["retime_over"])
        self.assertIn("l1", st["fast_reading"])
        self.assertEqual(st["voices"],
                         ["guest", "narrator"])

    def test_empty_stats(self):
        st = self.compile(ln=[], sc=[],
                          captions=[])["stats"]
        self.assertTrue(st["no_lines"])
        self.assertTrue(st["no_scenes"])
        self.assertEqual(st["caption_coverage"], 0.0)
        self.assertEqual(st["makespan_s"], 0.0)

    def test_invalid_inputs(self):
        bad_calls = [
            (("", lines(), scenes(), 8.0), {}),
            (("t", lines(), scenes(), 0), {}),
            (("t", "nope", scenes(), 8.0), {}),
            (("t", [{"label": "x"}], scenes(), 8.0),
             {}),
            (("t", lines(), [{"id": "s"}], 8.0), {}),
            (("t", lines(), scenes(), 8.0),
             {"workers": 0}),
            (("t", lines(), scenes(), 8.0),
             {"max_cps": "20"}),
            (("t", lines(), scenes(), 8.0),
             {"captions": [{"start_s": 0,
                            "end_s": 0}]}),
        ]
        for args, kw in bad_calls:
            with self.assertRaises(ValueError):
                narrsync.narrsync_compile(*args, **kw)

    def test_svg_chapters_manifest_png(self):
        kw = {"captions": captions()}
        args = ("dawn-demo", lines(), scenes(), 8.0)
        svg = narrsync.narrsync_svg_text(*args, **kw)
        self.assertEqual(hashlib.sha256(
            svg.encode()).hexdigest(), PEN_SVG_SHA)
        self.assertIn("l2 slot 6.8cps", svg)
        chapters = narrsync.narrsync_chapters_text(
            *args, **kw)
        self.assertEqual(hashlib.sha256(
            chapters.encode()).hexdigest(),
            PEN_CHAPTERS_SHA)
        self.assertIn("line 3.000..5.400 l2 [sc1]",
                      chapters)
        manifest = narrsync.narrsync_manifest_text(
            *args, **kw)
        self.assertEqual(hashlib.sha256(
            manifest.encode()).hexdigest(),
            PEN_MANIFEST_SHA)
        self.assertIn("makespan 6.000s", manifest)
        png = narrsync.narrsync_png_bytes(*args, **kw)
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)
        self.assertTrue(png.startswith(b"\x89PNG"))


class NarrsyncGateTests(unittest.TestCase):
    def report(self, **over):
        return narrsync.narrsync_report(
            narrsync.narrsync_plan(bundle(**over)))

    def codes(self, **over):
        return {f["code"] for f in
                self.report(**over)["findings"]}

    def test_good_pen_sha(self):
        report = self.report()
        self.assertTrue(report["narrsync_ready"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_COMPILE_SHA)
        self.assertEqual(report_sha(report),
                         PEN_GOOD_SHA)
        self.assertIn(
            "SHIPS", narrsync.narrsync_text(
                narrsync.narrsync_plan(bundle())))

    def test_bad_pen_sha(self):
        ln = lines()
        ln[-1] = dict(ln[-1], slot_end_s=9.5)
        report = self.report(licence="MIT", lines=ln)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_BAD_FACTS_SHA)
        self.assertEqual(report_sha(report),
                         PEN_BAD_SHA)
        codes = {f["code"] for f in report["findings"]}
        self.assertEqual(
            codes, {"narrsync-licence",
                    "narrsync-outside",
                    "narrsync-retime"})

    def test_warn_pen_sha(self):
        ln = [dict(x, label="") for x in lines()]
        report = self.report(lines=ln)
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_WARN_FACTS_SHA)
        self.assertEqual(report_sha(report),
                         PEN_WARN_SHA)
        self.assertEqual(report["findings"][0]["code"],
                         "narrsync-unlabelled")

    def test_board_status_and_failed(self):
        codes = self.codes(board={}, status="weird")
        self.assertIn("narrsync-board-undeclared",
                      codes)
        self.assertIn("narrsync-status-unknown", codes)
        self.assertIn("narrsync-output-failed",
                      self.codes(status="failed"))

    def test_empty_duplicate_unknown_block(self):
        self.assertIn("narrsync-no-lines",
                      self.codes(lines=[]))
        self.assertIn("narrsync-no-scenes",
                      self.codes(scenes=[]))
        ln = lines() + [dict(lines()[0])]
        self.assertIn("narrsync-duplicate-id",
                      self.codes(lines=ln))
        ln = lines()
        ln[0] = dict(ln[0], scene="nope")
        self.assertIn("narrsync-unknown-scene",
                      self.codes(lines=ln))

    def test_missing_take_caption_block(self):
        ln = lines()
        ln[0] = dict(ln[0], take_s=None)
        self.assertIn("narrsync-missing-take",
                      self.codes(lines=ln))
        self.assertIn("narrsync-caption-coverage",
                      self.codes(captions=[]))
        self.assertIn(
            "narrsync-invalid-input",
            self.codes(lines=[{"id": "x"}]))

    def test_drift_overflow_voice_warn(self):
        ln = lines()
        ln[0] = dict(ln[0], take_s=4.0, voice="guest")
        codes = self.codes(lines=ln)
        self.assertIn("narrsync-drift", codes)
        self.assertIn("narrsync-scene-overflow", codes)
        self.assertIn("narrsync-voice-mix", codes)

    def test_tampered_rendered(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                title="tampered")
        report = narrsync.narrsync_report(
            narrsync.narrsync_plan(data))
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("narrsync-rendered-mismatch",
                      codes)

    def test_waiver_exact_code_reason(self):
        ln = [dict(x, label="") for x in lines()]
        report = self.report(
            lines=ln,
            accepted=[{"code": "narrsync-unlabelled",
                       "reason": "labels not needed"}])
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["waived"],
                         ["narrsync-unlabelled"])
        codes = self.codes(
            lines=ln,
            accepted=[{"code": "narrsync-unlabelled"}])
        self.assertIn("narrsync-accept-no-reason",
                      codes)

    def test_check_foreign_coverage(self):
        with self.assertRaises(ValueError):
            narrsync.narrsync_check({"kind": "bisub"})
        cov = narrsync.narrsync_coverage()
        self.assertEqual((cov["total"], cov["enforced"]),
                         (7, 7))
        self.assertEqual(
            cov["guarantees"],
            ["declared", "tracked", "voiced",
             "aligned", "scheduled", "captioned",
             "rendered"])


class NarrsyncHandlerTests(unittest.TestCase):
    def test_measure_mode(self):
        data = bundle()
        del data["rendered"]
        out = narrsync.HANDLERS["film.narrsync"](data)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["narrsync_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_declared_mode(self):
        out = narrsync.HANDLERS["film.narrsync"](
            bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"],
                         "film.narrsync")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            narrsync.HANDLERS["film.narrsync"](
                {"board": {}})

    def test_demo_file_hash(self):
        with open("examples/narrsync_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 245)
        body = {k: v for k, v in demo.items()
                if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(
            demo["sample_application"]["sha256"],
            PEN_COMPILE_SHA)
        self.assertEqual(
            report_sha(demo["narrsync_success"]),
            PEN_GOOD_SHA)
        self.assertEqual(
            report_sha(demo["narrsync_warnings"]),
            PEN_WARN_SHA)
        self.assertEqual(
            report_sha(demo["narrsync_failure"]),
            PEN_BAD_SHA)


class NarrsyncRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertEqual(len(core.HANDLERS), 275)
        self.assertIn("film.narrsync", core.HANDLERS)

    def test_plan_selects(self):
        plan = core.plan(
            "مزامنة سرد انجراف لقطة توليف narrsync "
            "narration sync drift makespan")
        ids = [s["id"] for s in plan["steps"]]
        self.assertIn("film.narrsync", ids)


if __name__ == "__main__":
    unittest.main()
