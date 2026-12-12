"""اختبارات بوابة film.layoutaudit (تدقيق تخطيط).

مقطع إثبات القلم الحي نفسه
(layoutaudit-lantern-demo: 3 مشاهد و28 ثانية
وإعادة تصيير hook+derive)؛ حقائق الإثبات معاد
إنتاجها بالهاش: التجميع وSVG والبيان وتصدير
JSON بصيغة حزمة القلم وCSV ولوحة PNG كلها
مطابقة لتشغيل وحدة القلم وملفاته المنشورة.
السيئة رخصة MIT وصوت مدفوع، والتحذيرية خاصة
بالوردة (لا إعادة تصيير؛ القلم لا تحذير عنده)
وموثّقتان. دلتا بعد packcheck حتى 5e301f3.
"""
import copy
import hashlib
import json
import unittest

from white_rose import layoutaudit

GOOD_SHA = "c34ecea580bb9bfc799b7ba5b8ab4af9f12e2f0642b095d35f88b7069166d9e4"
BAD_SHA = "65219efe544ef468da364cf005a296651cece4e61108adf8f4e8d228f8534399"
WARN_SHA = "f97c5046581353fa50b3a07246ba727b5d63024ae6aaf077232a308b9857de8b"
COMPILE_SHA = "950e1df186eca38efb75f052472f3f8afcf7c38424e1eb1e108aedb11015ddaf"
SVG_SHA = "b05faa73"
MANIFEST_SHA = "24ae64c1"
EXPORT_JSON_SHA = "7ef3ceca"
EXPORT_CSV_SHA = "a0185906"
PNG_SHA = "535e1ebfc3848bef9d8231c558fec856359a06e310613daf05884b9614a071fb"


def bundle(mutate=None):
    data = copy.deepcopy(
        layoutaudit.layoutaudit_demo_bundle())
    if mutate is not None:
        mutate(data)
    data["rerender_set"] = \
        layoutaudit.layoutaudit_rerender_set(data)
    compiled = layoutaudit._layoutaudit_compile_bundle(data)
    data["compile_hash"] = compiled["compile_hash"]
    data["rendered"] = compiled
    data["status"] = "completed"
    data["accepted"] = []
    return data


def report_of(data):
    return layoutaudit.layoutaudit_report(
        layoutaudit.layoutaudit_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class LayoutauditCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = bundle()["rendered"]
        self.assertEqual(out["compile_hash"], COMPILE_SHA)
        self.assertEqual(out["scenes"], 3)
        self.assertEqual(out["rerender"],
                         ["derive", "hook"])
        self.assertEqual(out["total_s"], 28.0)

    def test_units(self):
        self.assertEqual(
            layoutaudit.layoutaudit_overlap_area(
                [0, 0, 10, 10], [5, 5, 10, 10]), 25.0)
        self.assertEqual(
            layoutaudit.layoutaudit_text_lines(
                "hello world", 920, 54), 1)
        self.assertEqual(
            layoutaudit.layoutaudit_voice_seconds(10, 2.5),
            4.0)
        self.assertEqual(
            layoutaudit.LAYOUTAUDIT_MAX_OVERLAP, 0.02)

    def test_exports_proof(self):
        data = bundle()
        pen = {k: v for k, v in data.items()
               if k not in ("board", "licence", "rendered",
                            "status", "accepted")}
        pairs = (
            (layoutaudit.layoutaudit_svg_text(data), SVG_SHA),
            (layoutaudit.layoutaudit_manifest_text(data),
             MANIFEST_SHA),
            (layoutaudit.layoutaudit_export_json_text(pen),
             EXPORT_JSON_SHA),
            (layoutaudit.layoutaudit_export_csv_text(data),
             EXPORT_CSV_SHA))
        for text, want in pairs:
            digest = hashlib.sha256(
                text.encode()).hexdigest()
            self.assertTrue(digest.startswith(want), want)

    def test_png_board(self):
        png = layoutaudit.layoutaudit_png_bytes(bundle())
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            layoutaudit.layoutaudit_compile("", {})

    def test_deepcopy_isolation(self):
        data = bundle()
        snapshot = copy.deepcopy(data["scenes"])
        layoutaudit._layoutaudit_compile_bundle(data)
        self.assertEqual(data["scenes"], snapshot)


class LayoutauditGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["layoutaudit_ready"])

        def paid(data):
            data["voice"] = "paid-cloud"
        bad = bundle(paid)
        bad["licence"] = "MIT"
        bad = report_of(bad)
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        def fresh(data):
            data["previous_hashes"]["hook"] = \
                layoutaudit.layoutaudit_scene_hash(
                    data["scenes"][0])
        warn = report_of(bundle(fresh))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("layoutaudit-no-rerender",
                      warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_frame_overlap_textfit_block(self):
        def frame(data):
            data["scenes"][0]["elements"][0]["box"] = \
                [10, 80, 920, 90]
        rep = report_of(bundle(frame))
        self.assertIn("layoutaudit-frame", rep["by_code"])

        def overlap(data):
            data["scenes"][0]["elements"][1]["box"] = \
                [80, 80, 920, 90]
        rep = report_of(bundle(overlap))
        self.assertIn("layoutaudit-overlap", rep["by_code"])

        def textfit(data):
            data["scenes"][0]["elements"][0]["text"] = \
                "word " * 200
        rep = report_of(bundle(textfit))
        self.assertIn("layoutaudit-textfit", rep["by_code"])

    def test_voice_tiling_selective_block(self):
        def voice(data):
            data["scenes"][0]["narration"] = "word " * 100
        rep = report_of(bundle(voice))
        self.assertIn("layoutaudit-voice", rep["by_code"])

        def tiling(data):
            data["scenes"][1]["start_s"] = 9.0
        rep = report_of(bundle(tiling))
        self.assertIn("layoutaudit-tiling", rep["by_code"])

        data = bundle()
        data["rerender_set"] = ["hook"]
        rep = report_of(data)
        self.assertIn("layoutaudit-selective",
                      rep["by_code"])

    def test_licence_block(self):
        data = bundle()
        data["licence"] = "MIT"
        rep = report_of(data)
        self.assertIn("layoutaudit-licence", rep["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"]["total_s"] = 99
        rep = report_of(data)
        self.assertIn("layoutaudit-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["layoutaudit_verified"])

    def test_accepted_waiver(self):
        def fresh(data):
            data["previous_hashes"]["hook"] = \
                layoutaudit.layoutaudit_scene_hash(
                    data["scenes"][0])
        data = bundle(fresh)
        data["accepted"] = [{
            "code": "layoutaudit-no-rerender",
            "reason": "no rerender accepted"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [
            {"code": "layoutaudit-no-rerender"}]
        rep = report_of(data)
        self.assertIn("layoutaudit-accept-no-reason",
                      rep["by_code"])

    def test_coverage_eight(self):
        cov = layoutaudit.layoutaudit_coverage()
        self.assertEqual(cov["total"], 8)
        self.assertEqual(cov["enforced"], 8)
        self.assertEqual(cov["guarantees"], [
            "frame", "overlap", "textfit", "voice",
            "tiling", "selective", "local", "ship"])

    def test_text_and_check(self):
        plan = layoutaudit.layoutaudit_plan(bundle())
        check = layoutaudit.layoutaudit_check(plan)
        self.assertTrue(check["ok"])
        text = layoutaudit.layoutaudit_text(plan)
        self.assertIn("layoutaudit_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            layoutaudit.layoutaudit_check({})
        self.assertEqual(str(ctx.exception),
                         "not a layoutaudit_plan dict")

    def test_handler_measure_and_declared(self):
        handler = layoutaudit.HANDLERS["film.layoutaudit"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["layoutaudit_ready"])
        self.assertEqual(
            measured["rendered"]["compile_hash"],
            COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = layoutaudit.HANDLERS["film.layoutaudit"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class LayoutauditRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.layoutaudit",
                      layoutaudit.HANDLERS)
        self.assertIn("film.layoutaudit", layoutaudit.INFO)

    def test_factory_binding(self):
        self.assertEqual(
            layoutaudit.layoutaudit_check.__name__,
            "layoutaudit_check")
        self.assertEqual(
            layoutaudit.layoutaudit_check.__module__,
            "white_rose.layoutaudit")
        self.assertIn("layoutaudit_plan",
                      layoutaudit.layoutaudit_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/layoutaudit_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 369)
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
            report_sha(demo["layoutaudit_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["layoutaudit_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["layoutaudit_failure"]),
            BAD_SHA)


if __name__ == "__main__":
    unittest.main()
