"""اختبارات بوابة film.tweenflow (بينيات مفتاحين).

مقطع إثبات القلم الحي نفسه (tweenflow-wing-demo:
جناح يرفرف، 3 ضربات و11 نقطة و5 بينيات و7 إطارات
وشبكة 5x4)؛ حقائق الإثبات معاد إنتاجها بالهاش:
التجميع والبيان وتصدير JSON بصيغة حزمة القلم
وCSV ولوحة PNG وGIF المتحرك كلها مطابقة لملفات
القلم المنشورة. السيئة رخصة MIT ومصيّر سحابي،
والتحذيرية خاصة بالوردة (مصيّر mock؛ القلم لا
تحذير عنده) وموثّقتان. رخصة المضيف غير موثّقة
عند القلم، عقد فقط. blob d1051a22.
"""
import copy
import hashlib
import json
import unittest

from white_rose import tweenflow

GOOD_SHA = "8c705fa4e623883dd4c874e4e618fb7cfa78f5cf19e2827e18eebb8dd5a9333c"
BAD_SHA = "084e4b33521ea5a1950d71a779d1692ef5997fd657c2936382b6ec314eec0367"
WARN_SHA = "96fef7c8c17ea4b38ee9fd068876687daa72ed2b817808de14bc0c9855008c4d"
COMPILE_SHA = "f55623e353484eaf30042055c503e2959327dbfa88f18d72725c9040b92b4f3f"
MANIFEST_SHA = "cb1ae583"
EXPORT_JSON_SHA = "229c02b7"
EXPORT_CSV_SHA = "7085803e"
PNG_SHA = "991871b1e82682bdcdc71f5e118470f5b5f2f2546abbc9a82cf1a2ebb37d64ea"
GIF_SHA = "bfc015385368563ac037499e2996d76f05954184a9f3189d1b01a914562a6a73"


def refresh(data):
    m = tweenflow.tweenflow_measure(data)
    data["measures"] = {k: m[k] for k in (
        "frames", "points", "max_jump", "spacing_ratio",
        "folded")}
    data["outputs"] = tweenflow.tweenflow_outputs(data)
    return data


def bundle(mutate=None):
    data = copy.deepcopy(tweenflow.tweenflow_demo_bundle())
    if mutate is not None:
        mutate(data)
    compiled = tweenflow._tweenflow_compile_bundle(data)
    data["compile_hash"] = compiled["compile_hash"]
    data["rendered"] = compiled
    data["status"] = "completed"
    data["accepted"] = []
    return data


def mock_renderer(data):
    data["renderer"] = "mock"


def report_of(data):
    return tweenflow.tweenflow_report(
        tweenflow.tweenflow_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class TweenflowCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = bundle()["rendered"]
        self.assertEqual(out["compile_hash"], COMPILE_SHA)
        self.assertEqual(out["timing"], "smooth")
        self.assertEqual(out["fps"], 12)
        self.assertEqual(out["frames"], 7)
        self.assertEqual(out["points"], 11)
        self.assertEqual(out["max_jump"], 0.05537)
        self.assertEqual(out["spacing_ratio"], 3.25)
        self.assertEqual(out["folded"], 0)

    def test_units_ease_and_frames(self):
        self.assertEqual(tweenflow.tweenflow_ease(
            "linear", 0.3), 0.3)
        self.assertEqual(tweenflow.tweenflow_ease(
            "smooth", 0.0), 0.0)
        self.assertEqual(tweenflow.tweenflow_ease(
            "smooth", 1.0), 1.0)
        self.assertLess(tweenflow.tweenflow_ease(
            "smooth", 0.25), 0.25)
        with self.assertRaises(ValueError):
            tweenflow.tweenflow_ease("bounce", 0.5)
        data = bundle()
        frames = tweenflow.tweenflow_frames(data)
        self.assertEqual(len(frames), 7)
        self.assertEqual(frames[0], [[list(p) for p in s]
                                     for s in data["key_a"]])
        self.assertEqual(frames[-1], [[list(p) for p in s]
                                      for s in data["key_b"]])
        self.assertAlmostEqual(frames[3][0][2][1],
                               (0.35 + 0.12) / 2, places=6)

    def test_units_measure_and_grid(self):
        data = bundle()
        m = tweenflow.tweenflow_measure(data)
        self.assertEqual(m["frames"], 7)
        self.assertEqual(m["points"], 11)
        self.assertEqual(m["folded"], 0)
        self.assertEqual(m["min_area"], 0.041299)
        self.assertEqual(m["max_displace"], 0.045826)
        grid = tweenflow.tweenflow_grid(data)
        self.assertEqual(grid["triangles"], 24)
        self.assertEqual(grid["folded"], 0)
        linear = copy.deepcopy(data)
        linear["timing"] = "linear"
        self.assertEqual(tweenflow.tweenflow_measure(
            linear)["spacing_ratio"], 1.0)

    def test_exports_proof(self):
        data = bundle()
        pen = {k: v for k, v in data.items()
               if k not in ("board", "licence", "rendered",
                            "status", "accepted")}
        pen["licence"] = pen.pop("upstream_licence")
        pairs = (
            (tweenflow.tweenflow_manifest_text(data),
             MANIFEST_SHA),
            (tweenflow.tweenflow_export_json_text(pen),
             EXPORT_JSON_SHA),
            (tweenflow.tweenflow_export_csv_text(data),
             EXPORT_CSV_SHA))
        for text, want in pairs:
            digest = hashlib.sha256(
                text.encode()).hexdigest()
            self.assertTrue(digest.startswith(want), want)
        self.assertIn("frame,stroke,point,x,y",
                      tweenflow.tweenflow_export_csv_text(data))
        self.assertIn("frames 7 points 11 timing smooth",
                      tweenflow.tweenflow_manifest_text(data))
        self.assertEqual(data["outputs"]["gif"]["file"],
                         "tween/wing.gif")
        self.assertEqual(data["outputs"]["gif"]["frames"], 7)

    def test_png_board_and_gif(self):
        data = bundle()
        png = tweenflow.tweenflow_png_bytes(data)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)
        gif = tweenflow.tweenflow_gif_bytes(data)
        self.assertTrue(gif.startswith(b"GIF8"))
        self.assertEqual(hashlib.sha256(gif).hexdigest(),
                         GIF_SHA)
        self.assertEqual(tweenflow.tweenflow_gif_frames(gif),
                         7)

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            tweenflow.tweenflow_compile("", {})
        with self.assertRaises(ValueError):
            tweenflow.tweenflow_plan("nope")
        data = bundle()
        data["key_b"][0] = data["key_b"][0][:-1]
        with self.assertRaises(ValueError):
            tweenflow.tweenflow_frames(data)

    def test_deepcopy_isolation(self):
        data = bundle()
        snapshot = copy.deepcopy(data["outputs"])
        tweenflow._tweenflow_compile_bundle(data)
        self.assertEqual(data["outputs"], snapshot)


class TweenflowGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["tweenflow_ready"])

        def cloud(data):
            data["renderer"] = "cloud-tweenflow"
        bad = bundle(cloud)
        bad["licence"] = "MIT"
        bad = report_of(bad)
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        warn = report_of(bundle(mock_renderer))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("tweenflow-mock-renderer",
                      warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_match_and_timing_block(self):
        data = bundle()
        data["key_b"][0] = data["key_b"][0][:-1]
        rep = report_of(data)
        self.assertIn("tweenflow-match", rep["by_code"])
        self.assertFalse(rep["ok"])

        def measures(data):
            data["measures"]["max_jump"] = 0.5
        rep = report_of(bundle(measures))
        self.assertIn("tweenflow-timing", rep["by_code"])

        def still(data):
            data["key_b"] = copy.deepcopy(data["key_a"])
            refresh(data)
        rep = report_of(bundle(still))
        self.assertIn("tweenflow-timing", rep["by_code"])

    def test_jump_and_warp_block(self):
        def teleport(data):
            data["in_betweens"] = 1
            data["key_b"] = [
                [[p[0], max(0.0, p[1] - 0.9)] for p in s]
                for s in data["key_a"]]
            refresh(data)
        rep = report_of(bundle(teleport))
        self.assertIn("tweenflow-jump", rep["by_code"])
        self.assertFalse(rep["ok"])

        def folded(data):
            pts = [list(p) for p in data["grid"]["points"]]
            pts[6], pts[8] = pts[8], pts[6]
            data["grid"] = {"cols": 5, "rows": 4,
                            "points": pts}
            refresh(data)
        rep = report_of(bundle(folded))
        self.assertIn("tweenflow-warp", rep["by_code"])
        self.assertFalse(rep["ok"])

    def test_gif_and_licence_block(self):
        def frames(data):
            data["outputs"]["gif"]["frames"] = 6
        rep = report_of(bundle(frames))
        self.assertIn("tweenflow-gif", rep["by_code"])

        def bundled(data):
            data["upstream_licence"]["assets_bundled"] = True
        rep = report_of(bundle(bundled))
        self.assertIn("tweenflow-licence", rep["by_code"])

        def verified(data):
            data["upstream_licence"]["code"] = "MIT"
        rep = report_of(bundle(verified))
        self.assertIn("tweenflow-licence", rep["by_code"])

    def test_local_block(self):
        def remote(data):
            data["remote_asset"] = \
                "https://example.invalid/x.png"
            data["account"] = "someone"
        rep = report_of(bundle(remote))
        self.assertIn("tweenflow-local", rep["by_code"])
        self.assertGreaterEqual(rep["errors"], 2)

    def test_ship_block(self):
        def hashed(data):
            data["outputs"]["board"]["hash"] = "0" * 64
        rep = report_of(bundle(hashed))
        self.assertIn("tweenflow-ship", rep["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"]["frames"] = 99
        rep = report_of(data)
        self.assertIn("tweenflow-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["tweenflow_verified"])

    def test_accepted_waiver(self):
        data = bundle(mock_renderer)
        data["accepted"] = [{
            "code": "tweenflow-mock-renderer",
            "reason": "mock bundle accepted"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [{
            "code": "tweenflow-mock-renderer"}]
        rep = report_of(data)
        self.assertIn("tweenflow-accept-no-reason",
                      rep["by_code"])

    def test_coverage_eight(self):
        cov = tweenflow.tweenflow_coverage()
        self.assertEqual(cov["total"], 8)
        self.assertEqual(cov["enforced"], 8)
        self.assertEqual(cov["guarantees"], [
            "match", "timing", "jump", "warp", "gif",
            "licence", "local", "ship"])
        self.assertEqual(
            tweenflow.tweenflow_coverage_summary(),
            {"guarantees": 8})

    def test_text_and_check(self):
        plan = tweenflow.tweenflow_plan(bundle())
        check = tweenflow.tweenflow_check(plan)
        self.assertTrue(check["ok"])
        text = tweenflow.tweenflow_text(plan)
        self.assertIn("tweenflow_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            tweenflow.tweenflow_check({})
        self.assertEqual(str(ctx.exception),
                         "not a tweenflow_plan dict")

    def test_handler_measure_and_declared(self):
        handler = tweenflow.HANDLERS["film.tweenflow"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["tweenflow_ready"])
        self.assertEqual(
            measured["rendered"]["compile_hash"],
            COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        unwrapped = handler({"bundle": bundle()})
        self.assertEqual(unwrapped["mode"], "declared")
        self.assertTrue(unwrapped["tweenflow_ready"])

    def test_handler_rejects(self):
        handler = tweenflow.HANDLERS["film.tweenflow"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class TweenflowRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.tweenflow", tweenflow.HANDLERS)
        self.assertIn("film.tweenflow", tweenflow.INFO)

    def test_factory_binding(self):
        self.assertEqual(tweenflow.tweenflow_check.__name__,
                         "tweenflow_check")
        self.assertEqual(tweenflow.tweenflow_check.__module__,
                         "white_rose.tweenflow")
        self.assertIn("tweenflow_plan",
                      tweenflow.tweenflow_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/tweenflow_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 381)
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
            report_sha(demo["tweenflow_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["tweenflow_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["tweenflow_failure"]), BAD_SHA)


if __name__ == "__main__":
    unittest.main()
