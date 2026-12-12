"""اختبارات بوابة film.framecap (عقد التقاط
الإطارات، run 127).

مهام وتعليقات إثبات القلم الحي نفسها (عرض
فجر: ثلاث مهام على 8 ثوانٍ، 240 إطارًا)؛
قاموس التجميع وهاشه والتقارير الجيدة والسيئة
والتحذيرية وSVG والفصول والبيان معاد إنتاجها
حرفيًا: التجميع 26cb3a1d… والجيدة c3e4b7b6…
والسيئة da557021… (رخصة MIT ومهمة أخيرة حتى
9.5، خطآن بلا تحذير) والتحذيرية babfdaf5…
(مهام بلا عناوين). PNG الخام 2b63360d…
وورقة القلم المنشورة مركّبة.
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, framecap

PEN_GOOD_SHA = ("c3e4b7b67d6f5e9807c7dc8e8495d33c"
                "67cffd295edba57f5728d8bb0be474f0")
PEN_BAD_SHA = ("da557021f117b70bb3b9bc98e03ed4de7"
               "f208dbad1ed726c66aeb649b130314f")
PEN_WARN_SHA = ("babfdaf549fc3ecd5b75e8a8b132fac2"
                "e3b9f00c3da4cd69db7cdc4ca17c0dc3")
PEN_COMPILE_SHA = ("26cb3a1df4085654b425c9a7bfe2fa5"
                   "9ab6bfa84504233594f10dadcf2a668f5")
PEN_SVG_SHA = ("7fd0e934fec390cfda69aa666c357528d"
               "28b73a472e9a943542814085916af16")
PEN_CHAPTERS_SHA = ("1bf44172e8932ece240cda10b0716d"
                    "7fd607029e7598883d2c44b02ff9754bfc")
PEN_MANIFEST_SHA = ("2d74ff5219ba231a8fedad74d57d2c8"
                    "22a2c904945015cf43e9435994a6469cf")
PNG_SHA = ("2b63360df951ce84a8749e0328954699a6a3a"
           "f89523954069e8f1236c03eb5e4")


def jobs():
    return [
        {"id": "intro", "label": "intro scene",
         "start_s": 0, "end_s": 3, "width": 1080,
         "height": 1920, "device_scale": 1,
         "format": "png", "style": "whiteboard",
         "name_pattern": "{scene}_{frame:06d}.{ext}"},
        {"id": "demo", "label": "demo scene",
         "start_s": 3, "end_s": 6, "width": 540,
         "height": 960, "device_scale": 2,
         "format": "png", "style": "vertical",
         "name_pattern": "{scene}_{frame:06d}.{ext}"},
        {"id": "outro", "label": "outro scene",
         "start_s": 6, "end_s": 8, "width": 1080,
         "height": 1920, "device_scale": 1,
         "format": "jpeg", "style": "vertical",
         "name_pattern": "{scene}_{frame:06d}.{ext}"}]


def captions():
    return [{"start_s": 0, "end_s": 4,
             "text": "good morning friend learn"},
            {"start_s": 4, "end_s": 8,
             "text": "three steps today now"}]


def bundle(**over):
    data = {"board": {"name": "dawn-demo"},
            "licence": "contract-only",
            "title": "dawn-demo", "jobs": jobs(),
            "duration_s": 8.0, "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = framecap.framecap_compile(
            data["title"], data["jobs"],
            data["duration_s"], captions=captions())
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True).encode()).hexdigest()


class FramecapCompileTests(unittest.TestCase):
    def compile(self, **kw):
        return framecap.framecap_compile(
            "dawn-demo", jobs(), 8.0,
            captions=captions(), **kw)

    def test_pen_compile_sha(self):
        self.assertEqual(self.compile()["sha256"],
                         PEN_COMPILE_SHA)

    def test_stats(self):
        st = self.compile()["stats"]
        self.assertEqual(st["jobs"], 3)
        self.assertEqual(st["total_frames"], 240)
        self.assertEqual(st["captured_frames"], 240)
        self.assertEqual(st["missed_count"], 0)
        self.assertEqual(st["est_total_bytes"],
                         470292480)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertEqual(st["formats"], ["jpeg", "png"])

    def test_schedule_names_and_sizes(self):
        req = self.compile()
        first = req["schedule"][0]
        self.assertEqual(first["filename"],
                         "intro_000000.png")
        self.assertEqual(first["est_bytes"],
                         round(1080 * 1920 * 1.2))
        demo = req["jobs"][1]
        self.assertEqual(
            (demo["width_px"], demo["height_px"]),
            (1080, 1920))
        self.assertEqual(req["schedule"][-1]["filename"],
                         "outro_000239.jpeg")

    def test_at_state(self):
        at = framecap.framecap_at(
            "dawn-demo", jobs(), 8.0, 4.0,
            captions=captions())
        self.assertEqual(at["frame"], 120)
        self.assertEqual(at["covering_jobs"], ["demo"])
        self.assertTrue(at["captured"])
        self.assertEqual(len(at["entries"]), 1)

    def test_at_out_of_range(self):
        with self.assertRaises(ValueError):
            framecap.framecap_at(
                "dawn-demo", jobs(), 8.0, 8.0)

    def test_requested_times_quantise(self):
        one = [dict(jobs()[0], end_s=1,
                    requested_times=[0.0, 0.002, 0.5,
                                     0.5, 2.0])]
        req = framecap.framecap_compile(
            "t", one, 1.0, captions=captions())
        st = req["stats"]
        self.assertEqual(st["captured_frames"], 2)
        self.assertEqual(st["duplicate_captures"],
                         ["intro:0", "intro:15"])
        self.assertEqual(st["out_of_range"], ["intro:60"])
        self.assertEqual(st["missed_count"], 28)
        self.assertIn("intro@0.002",
                      st["quantise_over"])

    def test_collision_and_unsafe(self):
        two = [dict(jobs()[0], end_s=1,
                    name_pattern="same.{ext}"),
               dict(jobs()[1], start_s=1, end_s=2,
                    name_pattern="../{scene}.{ext}")]
        req = framecap.framecap_compile(
            "t", two, 2.0, captions=captions())
        self.assertEqual(req["stats"]["collisions"],
                         ["../demo.png", "same.png"])
        self.assertEqual(req["stats"]["unsafe_names"],
                         ["../demo.png"])

    def test_unknown_format_and_odd(self):
        one = [dict(jobs()[0], format="tiff", width=541,
                    device_scale=1.5)]
        req = framecap.framecap_compile(
            "t", one, 8.0, captions=captions())
        st = req["stats"]
        self.assertEqual(st["unknown_formats"], ["tiff"])
        self.assertEqual(st["fractional_scales"],
                         ["intro"])

    def test_empty_stats(self):
        req = framecap.framecap_compile("t", [], 2.0)
        self.assertTrue(req["stats"]["no_jobs"])
        self.assertEqual(req["stats"]["captured_frames"],
                         0)

    def test_invalid_inputs(self):
        for args in (("", jobs(), 8.0),
                     ("t", jobs(), 0),
                     ("t", [dict(jobs()[0], width=8)], 8.0),
                     ("t", [dict(jobs()[0],
                                 name_pattern="{x}")], 8.0),
                     ("t", jobs(), 8.0)):
            with self.assertRaises(ValueError):
                if args[0] == "t" and args[1] == jobs():
                    framecap.framecap_compile(
                        *args, fps=0)
                else:
                    framecap.framecap_compile(*args)

    def test_svg_chapters_manifest_png(self):
        svg = framecap.framecap_svg_text(
            "dawn-demo", jobs(), 8.0, captions=captions())
        self.assertEqual(
            hashlib.sha256(svg.encode()).hexdigest(),
            PEN_SVG_SHA)
        chapters = framecap.framecap_chapters_text(
            "dawn-demo", jobs(), 8.0, captions=captions())
        self.assertEqual(
            hashlib.sha256(chapters.encode()).hexdigest(),
            PEN_CHAPTERS_SHA)
        manifest = framecap.framecap_manifest_text(
            "dawn-demo", jobs(), 8.0, captions=captions())
        self.assertEqual(
            hashlib.sha256(manifest.encode()).hexdigest(),
            PEN_MANIFEST_SHA)
        png = framecap.framecap_png_bytes(
            "dawn-demo", jobs(), 8.0, captions=captions())
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)


class FramecapGateTests(unittest.TestCase):
    def test_good_pen_sha(self):
        report = framecap.framecap_report(
            framecap.framecap_plan(bundle()))
        self.assertEqual(report_sha(report), PEN_GOOD_SHA)
        self.assertTrue(report["framecap_ready"])

    def test_bad_pen_sha(self):
        bad = jobs()
        bad[2] = dict(bad[2], end_s=9.5)
        report = framecap.framecap_report(
            framecap.framecap_plan(
                bundle(licence="MIT", jobs=bad)))
        self.assertEqual(report_sha(report), PEN_BAD_SHA)
        self.assertEqual(
            [f["code"] for f in report["findings"]],
            ["framecap-licence", "framecap-outside"])

    def test_warn_pen_sha(self):
        warn = jobs()
        for item in warn:
            item["label"] = ""
        report = framecap.framecap_report(
            framecap.framecap_plan(bundle(jobs=warn)))
        self.assertEqual(report_sha(report), PEN_WARN_SHA)
        self.assertEqual(
            [f["code"] for f in report["findings"]],
            ["framecap-unlabelled"])

    def test_board_status_and_failed(self):
        report = framecap.framecap_report(
            framecap.framecap_plan(
                bundle(board={}, status="failed")))
        codes = [f["code"] for f in report["findings"]]
        self.assertIn("framecap-board-undeclared", codes)
        self.assertIn("framecap-output-failed", codes)

    def test_empty_duplicate_block(self):
        report = framecap.framecap_report(
            framecap.framecap_plan(bundle(jobs=[])))
        self.assertIn(
            "framecap-no-jobs",
            [f["code"] for f in report["findings"]])
        dup = jobs() + [dict(jobs()[0])]
        report = framecap.framecap_report(
            framecap.framecap_plan(bundle(jobs=dup)))
        self.assertIn(
            "framecap-duplicate-id",
            [f["code"] for f in report["findings"]])

    def test_unknown_caption_block(self):
        one = [dict(jobs()[0], format="tiff")]
        report = framecap.framecap_report(
            framecap.framecap_plan(
                bundle(jobs=one, captions=[])))
        codes = [f["code"] for f in report["findings"]]
        self.assertIn("framecap-unknown-format", codes)
        self.assertIn("framecap-caption-coverage", codes)

    def test_tampered_rendered(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                title="tampered")
        report = framecap.framecap_report(
            framecap.framecap_plan(data))
        self.assertIn(
            "framecap-rendered-mismatch",
            [f["code"] for f in report["findings"]])

    def test_waiver_exact_code_reason(self):
        warn = jobs()
        for item in warn:
            item["label"] = ""
        report = framecap.framecap_report(
            framecap.framecap_plan(bundle(
                jobs=warn,
                accepted=[{"code": "framecap-unlabelled",
                           "reason": "labels in host"}])))
        self.assertEqual(report["waived"],
                         ["framecap-unlabelled"])
        self.assertEqual(report["warnings"], 0)

    def test_check_foreign_coverage(self):
        plan = framecap.framecap_plan(bundle())
        check = framecap.framecap_check(plan)
        self.assertTrue(check["ok"])
        self.assertEqual(
            check["coverage"]["total"], 7)
        with self.assertRaises(ValueError):
            framecap.framecap_check({"kind": "other"})

    def test_measure_mode(self):
        data = bundle()
        del data["rendered"]
        out = framecap.HANDLERS["film.framecap"](data)
        self.assertEqual(out["mode"], "measure")
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_declared_mode(self):
        out = framecap.HANDLERS["film.framecap"](bundle())
        self.assertEqual(out["mode"], "declared")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            framecap.HANDLERS["film.framecap"](
                {"board": {}})

    def test_demo_file_hash(self):
        with open("examples/framecap_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 249)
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
            report_sha(demo["framecap_success"]),
            PEN_GOOD_SHA)
        self.assertEqual(
            report_sha(demo["framecap_warnings"]),
            PEN_WARN_SHA)
        self.assertEqual(
            report_sha(demo["framecap_failure"]),
            PEN_BAD_SHA)


class FramecapRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertEqual(len(core.HANDLERS), 329)
        self.assertIn("film.framecap", core.HANDLERS)

    def test_plan_selects(self):
        plan = core.plan(
            "التقاط إطارات جدول مهام تصوير "
            "framecap frame capture schedule")
        ids = [s["id"] for s in plan["steps"]]
        self.assertIn("film.framecap", ids)


if __name__ == "__main__":
    unittest.main()
