"""اختبارات بوابة film.sketchloop (رسم، نظر، إصلاح).

مقطع إثبات القلم الحي نفسه (sketchloop-harbour-demo:
6 عقد و6 حواف وسلسلة 5 وسمة 200)؛ حقائق الإثبات
معاد إنتاجها بالهاش: التجميع وSVG والبيان وتصدير
JSON بصيغة حزمة القلم وCSV ولوحة PNG كلها مطابقة
لملفات القلم المنشورة. السيئة رخصة MIT وبصمة SVG
مبدّلة، والتحذيرية خاصة بالوردة (جولة أولى نظيفة
تمامًا؛ القلم لا تحذير عنده) وموثّقتان.
"""
import copy
import hashlib
import json
import unittest

from white_rose import sketchloop

GOOD_SHA = "97a48f37e83f7898a7afdaf7b72fb442dc0fd6f8bf691d2420c17b8710482abd"
BAD_SHA = "03af2ecd33060d67772eb348a7083f76b6443b649706f963ade2eabe04aba288"
WARN_SHA = "664076a4c98944a599f37d61f799fe7839fa7ec17d465bce0be20e417daadd11"
COMPILE_SHA = "c810b5c676663b75f2e5539cad1eef866af6a7c3b21c043a366d63ba280a1089"
SVG_SHA = "efe4df54"
MANIFEST_SHA = "1d7e449a"
EXPORT_JSON_SHA = "12a5d7b1"
EXPORT_CSV_SHA = "735e4f6f"
PNG_SHA = "29dd49e60f1ab9d5db54cc486b12aa2ee59fdecfe41e3d7dcc7e45eccd97d0a0"


def bundle(mutate=None):
    data = copy.deepcopy(sketchloop.sketchloop_demo_bundle())
    if mutate is not None:
        mutate(data)
    compiled = sketchloop._sketchloop_compile_bundle(data)
    data["compile_hash"] = compiled["compile_hash"]
    data["rendered"] = compiled
    data["status"] = "completed"
    data["accepted"] = []
    return data


def report_of(data):
    return sketchloop.sketchloop_report(
        sketchloop.sketchloop_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class SketchloopCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = bundle()["rendered"]
        self.assertEqual(out["compile_hash"], COMPILE_SHA)
        self.assertEqual(out["nodes"], 6)
        self.assertEqual(out["edges"], 6)
        self.assertEqual(out["chain"], 5)
        self.assertEqual(out["theme_id"], 200)

    def test_units(self):
        data = bundle()
        parsed = sketchloop.sketchloop_parse(data["source"])
        self.assertEqual(len(parsed["nodes"]), 6)
        self.assertTrue(parsed["sketch"])
        self.assertEqual(
            sketchloop.sketchloop_longest_chain(parsed), 5)
        boxes = sketchloop.sketchloop_layout(parsed)
        self.assertEqual(boxes["ship"]["level"], 4)
        self.assertNotEqual(boxes["render"]["y"],
                            boxes["voice"]["y"])
        self.assertGreaterEqual(
            sketchloop.sketchloop_contrast("#f4f6fb",
                                           "#1e2a32"), 4.5)
        self.assertLess(
            sketchloop.sketchloop_contrast("#777777",
                                           "#888888"), 4.5)
        steps = sketchloop.sketchloop_steps(parsed, 0.8)
        self.assertEqual(len(steps), 6)
        self.assertAlmostEqual(steps[-1]["until_s"], 4.8)
        self.assertEqual(
            data["outputs"]["raster"]["file"],
            "sketches/harbour-flow.gif")

    def test_exports_proof(self):
        data = bundle()
        pen = {k: v for k, v in data.items()
               if k not in ("board", "licence", "rendered",
                            "status", "accepted")}
        pairs = (
            (sketchloop.sketchloop_svg_text(data), SVG_SHA),
            (sketchloop.sketchloop_manifest_text(data),
             MANIFEST_SHA),
            (sketchloop.sketchloop_export_json_text(pen),
             EXPORT_JSON_SHA),
            (sketchloop.sketchloop_export_csv_text(data),
             EXPORT_CSV_SHA))
        for text, want in pairs:
            digest = hashlib.sha256(
                text.encode()).hexdigest()
            self.assertTrue(digest.startswith(want), want)

    def test_png_board(self):
        png = sketchloop.sketchloop_png_bytes(bundle())
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            sketchloop.sketchloop_compile("", {})
        parsed = sketchloop.sketchloop_parse(
            sketchloop.SKETCHLOOP_DEMO_SOURCE
            + "ship -> brief\n")
        with self.assertRaises(ValueError):
            sketchloop.sketchloop_levels(parsed)

    def test_deepcopy_isolation(self):
        data = bundle()
        snapshot = copy.deepcopy(data["loop_rounds"])
        sketchloop._sketchloop_compile_bundle(data)
        self.assertEqual(data["loop_rounds"], snapshot)


class SketchloopGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["sketchloop_ready"])

        bad = bundle()
        bad["licence"] = "MIT"
        bad["outputs"]["svg"]["hash"] = "0" * 64
        bad = report_of(bad)
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        def clean_first(data):
            data["loop_rounds"][0]["defects"] = []
        warn = report_of(bundle(clean_first))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("sketchloop-clean-first-round",
                      warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_source_chain_grid_block(self):
        def unknown(data):
            data["source"] += "ship -> nowhere\n"
            data["outputs"] = \
                sketchloop.sketchloop_outputs(data)
        rep = report_of(bundle(unknown))
        self.assertIn("sketchloop-source", rep["by_code"])

        def cycle(data):
            data["source"] += "ship -> brief\n"
        # compile inside bundle() would raise on a cycle;
        # declare it raw instead, as the Pen test does.
        data = bundle()
        cycle(data)
        rep = report_of(data)
        self.assertIn("sketchloop-chain", rep["by_code"])

        def rows(data):
            data["grid_rows"] = {"3": 2}
        rep = report_of(bundle(rows))
        self.assertIn("sketchloop-grid", rep["by_code"])

    def test_contrast_loop_steps_trio_local_block(self):
        def contrast(data):
            data["contrast"] = 1.0
        rep = report_of(bundle(contrast))
        self.assertIn("sketchloop-contrast", rep["by_code"])

        def dirty(data):
            data["loop_rounds"][-1]["defects"] = [
                {"node": "ship", "fix": "move",
                 "resolved": False}]
        rep = report_of(bundle(dirty))
        self.assertIn("sketchloop-loop", rep["by_code"])

        def duration(data):
            data["duration_s"] = 9.9
        rep = report_of(bundle(duration))
        self.assertIn("sketchloop-steps", rep["by_code"])

        data = bundle()
        data["outputs"]["svg"]["hash"] = "0" * 64
        rep = report_of(data)
        self.assertIn("sketchloop-trio", rep["by_code"])

        def remote(data):
            data["renderer"] = "hosted-paid"
        rep = report_of(bundle(remote))
        self.assertIn("sketchloop-local", rep["by_code"])

    def test_licence_block(self):
        data = bundle()
        data["licence"] = "MIT"
        rep = report_of(data)
        self.assertIn("sketchloop-licence", rep["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"]["nodes"] = 99
        rep = report_of(data)
        self.assertIn("sketchloop-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["sketchloop_verified"])

    def test_accepted_waiver(self):
        def clean_first(data):
            data["loop_rounds"][0]["defects"] = []
        data = bundle(clean_first)
        data["accepted"] = [{
            "code": "sketchloop-clean-first-round",
            "reason": "clean first round accepted"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [
            {"code": "sketchloop-clean-first-round"}]
        rep = report_of(data)
        self.assertIn("sketchloop-accept-no-reason",
                      rep["by_code"])

    def test_coverage_nine(self):
        cov = sketchloop.sketchloop_coverage()
        self.assertEqual(cov["total"], 9)
        self.assertEqual(cov["enforced"], 9)
        self.assertEqual(cov["guarantees"], [
            "source", "chain", "grid", "contrast", "loop",
            "steps", "trio", "local", "ship"])

    def test_text_and_check(self):
        plan = sketchloop.sketchloop_plan(bundle())
        check = sketchloop.sketchloop_check(plan)
        self.assertTrue(check["ok"])
        text = sketchloop.sketchloop_text(plan)
        self.assertIn("sketchloop_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            sketchloop.sketchloop_check({})
        self.assertEqual(str(ctx.exception),
                         "not a sketchloop_plan dict")

    def test_handler_measure_and_declared(self):
        handler = sketchloop.HANDLERS["film.sketchloop"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["sketchloop_ready"])
        self.assertEqual(
            measured["rendered"]["compile_hash"], COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = sketchloop.HANDLERS["film.sketchloop"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class SketchloopRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.sketchloop", sketchloop.HANDLERS)
        self.assertIn("film.sketchloop", sketchloop.INFO)

    def test_factory_binding(self):
        self.assertEqual(sketchloop.sketchloop_check.__name__,
                         "sketchloop_check")
        self.assertEqual(
            sketchloop.sketchloop_check.__module__,
            "white_rose.sketchloop")
        self.assertIn("sketchloop_plan",
                      sketchloop.sketchloop_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/sketchloop_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 375)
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
            report_sha(demo["sketchloop_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["sketchloop_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["sketchloop_failure"]), BAD_SHA)


if __name__ == "__main__":
    unittest.main()
