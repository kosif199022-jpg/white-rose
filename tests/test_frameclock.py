"""اختبارات بوابة film.frameclock (صفحة بساعة افتراضية).

مقطع إثبات القلم الحي نفسه (frameclock-harbour-demo:
3 مشاهد و360 إطارًا عند 30fps و3 لقطات)؛ حقائق
الإثبات معاد إنتاجها بالهاش: التجميع وSVG
والبيان وتصدير JSON بصيغة حزمة القلم وCSV
ولوحة PNG كلها مطابقة لملفات القلم المنشورة.
السيئة رخصة MIT و3 إطارات ساقطة، والتحذيرية
خاصة بالوردة (لا تغيير معلن؛ القلم لا تحذير
عنده) وموثّقتان. دلتا حتى 684135b.
"""
import copy
import hashlib
import json
import unittest

from white_rose import frameclock

GOOD_SHA = "797266fc315169262aa77ba0349aec0fbaeb176688db70cf9bc58be185433900"
BAD_SHA = "6840e3e24a61e4e3b7fbac6e8982b5ff9dd1df754335adf6c3b26af7434c1cd8"
WARN_SHA = "2c1365a9fcfa07109254aa4b213e14e3697103ad5a94bcc064b0871efdcc3127"
COMPILE_SHA = "b047e0830370412ea404e2c722ee4a5c5f385e8f2d29ad9f1f70058f3217fc39"
SVG_SHA = "37c29116"
MANIFEST_SHA = "1687818e"
EXPORT_JSON_SHA = "928e9906"
EXPORT_CSV_SHA = "8f7e785a"
PNG_SHA = "4fdd17ceb56ea47d0e26e0d9ec51d8b5621b652cf1b077b4fd04f1392d9a9ca0"


def bundle(mutate=None):
    data = copy.deepcopy(frameclock.frameclock_demo_bundle())
    if mutate is not None:
        mutate(data)
    compiled = frameclock._frameclock_compile_bundle(data)
    data["compile_hash"] = compiled["compile_hash"]
    data["rendered"] = compiled
    data["status"] = "completed"
    data["accepted"] = []
    return data


def report_of(data):
    return frameclock.frameclock_report(
        frameclock.frameclock_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class FrameclockCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = bundle()["rendered"]
        self.assertEqual(out["compile_hash"], COMPILE_SHA)
        self.assertEqual(out["total_frames"], 360)
        self.assertEqual(out["scenes"], 3)
        self.assertEqual(out["snapshots"], 3)

    def test_units(self):
        data = bundle()
        self.assertEqual(
            frameclock.frameclock_total_frames(data), 360)
        self.assertEqual(
            frameclock.frameclock_frame_time(data, 195), 6.5)
        self.assertEqual(
            frameclock.frameclock_rerender_span(data),
            (4.5, 6.5))
        self.assertEqual(
            data["page"]["hash"],
            frameclock.frameclock_page_hash(data["page"]))

    def test_exports_proof(self):
        data = bundle()
        pen = {k: v for k, v in data.items()
               if k not in ("board", "licence", "rendered",
                            "status", "accepted")}
        pairs = (
            (frameclock.frameclock_svg_text(data), SVG_SHA),
            (frameclock.frameclock_manifest_text(data),
             MANIFEST_SHA),
            (frameclock.frameclock_export_json_text(pen),
             EXPORT_JSON_SHA),
            (frameclock.frameclock_export_csv_text(data),
             EXPORT_CSV_SHA))
        for text, want in pairs:
            digest = hashlib.sha256(
                text.encode()).hexdigest()
            self.assertTrue(digest.startswith(want), want)

    def test_png_board(self):
        png = frameclock.frameclock_png_bytes(bundle())
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            frameclock.frameclock_compile("", {})
        with self.assertRaises(ValueError):
            frameclock.frameclock_frame_time({"fps": 0}, 1)

    def test_deepcopy_isolation(self):
        data = bundle()
        snapshot = copy.deepcopy(data["scenes"])
        frameclock._frameclock_compile_bundle(data)
        self.assertEqual(data["scenes"], snapshot)


class FrameclockGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["frameclock_ready"])

        def dropped(data):
            data["capture"]["dropped_frames"] = 3
        bad = bundle(dropped)
        bad["licence"] = "MIT"
        bad = report_of(bad)
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        def no_change(data):
            data["change"] = None
        warn = report_of(bundle(no_change))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("frameclock-no-change", warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_page_clock_capture_block(self):
        def remote(data):
            data["page"]["html"] = \
                '<script src="https://cdn.example/x.js">' \
                '</script>'
            data["page"]["hash"] = \
                frameclock.frameclock_page_hash(data["page"])
        rep = report_of(bundle(remote))
        self.assertIn("frameclock-page", rep["by_code"])

        def total(data):
            data["total_frames"] = 359
        rep = report_of(bundle(total))
        self.assertIn("frameclock-clock", rep["by_code"])

        def dropped(data):
            data["capture"]["dropped_frames"] = 3
        rep = report_of(bundle(dropped))
        self.assertIn("frameclock-capture", rep["by_code"])

    def test_selfcheck_snapshot_rerender_block(self):
        def unresolved(data):
            data["self_checks"][0]["unresolved"] = 1
        rep = report_of(bundle(unresolved))
        self.assertIn("frameclock-selfcheck", rep["by_code"])

        def dwell(data):
            data["texts"][0]["end_s"] = 1.0
        rep = report_of(bundle(dwell))
        self.assertIn("frameclock-selfcheck", rep["by_code"])

        def missing(data):
            data["snapshots"] = data["snapshots"][:2]
        rep = report_of(bundle(missing))
        self.assertIn("frameclock-snapshot", rep["by_code"])

        def rerender_all(data):
            data["segments"][0]["action"] = "rerender"
        rep = report_of(bundle(rerender_all))
        self.assertIn("frameclock-rerender", rep["by_code"])

    def test_licence_block(self):
        data = bundle()
        data["licence"] = "MIT"
        rep = report_of(data)
        self.assertIn("frameclock-licence", rep["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"]["total_frames"] = 99
        rep = report_of(data)
        self.assertIn("frameclock-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["frameclock_verified"])

    def test_accepted_waiver(self):
        def no_change(data):
            data["change"] = None
        data = bundle(no_change)
        data["accepted"] = [{
            "code": "frameclock-no-change",
            "reason": "full render accepted"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [{"code": "frameclock-no-change"}]
        rep = report_of(data)
        self.assertIn("frameclock-accept-no-reason",
                      rep["by_code"])

    def test_coverage_eight(self):
        cov = frameclock.frameclock_coverage()
        self.assertEqual(cov["total"], 8)
        self.assertEqual(cov["enforced"], 8)
        self.assertEqual(cov["guarantees"], [
            "page", "clock", "capture", "selfcheck",
            "snapshot", "rerender", "local", "ship"])

    def test_text_and_check(self):
        plan = frameclock.frameclock_plan(bundle())
        check = frameclock.frameclock_check(plan)
        self.assertTrue(check["ok"])
        text = frameclock.frameclock_text(plan)
        self.assertIn("frameclock_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            frameclock.frameclock_check({})
        self.assertEqual(str(ctx.exception),
                         "not a frameclock_plan dict")

    def test_handler_measure_and_declared(self):
        handler = frameclock.HANDLERS["film.frameclock"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["frameclock_ready"])
        self.assertEqual(
            measured["rendered"]["compile_hash"], COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = frameclock.HANDLERS["film.frameclock"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class FrameclockRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.frameclock", frameclock.HANDLERS)
        self.assertIn("film.frameclock", frameclock.INFO)

    def test_factory_binding(self):
        self.assertEqual(frameclock.frameclock_check.__name__,
                         "frameclock_check")
        self.assertEqual(frameclock.frameclock_check.__module__,
                         "white_rose.frameclock")
        self.assertIn("frameclock_plan",
                      frameclock.frameclock_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/frameclock_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 371)
        body = {k: v for k, v in demo.items()
                if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(
            demo["sample_application"]["compile_hash"],
            COMPILE_SHA)
        self.assertEqual(
            report_sha(demo["frameclock_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["frameclock_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["frameclock_failure"]), BAD_SHA)


if __name__ == "__main__":
    unittest.main()
