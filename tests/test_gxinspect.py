"""اختبارات بوابة film.gxinspect (فحص مشاهد Manim).

مقطع إثبات القلم الحي نفسه (gxinspect-dua-explainer:
أربعة مشاهد و12 جسمًا كلها ناجحة تخطيطًا و540
إطارًا و41 كلمة سرد)؛ حقائق الإثبات معاد إنتاجها
بالهاش: التجميع والجيدة والسيئة (رخصة MIT وتوزيع
ثنائي لعجلات GPL) وSVG والبيان وتصدير JSON/CSV
ولوحة PNG كلها مطابقة لتشغيل وحدة القلم وملف
لوحته المنشور. التحذيرية خاصة بالوردة (بلا مشهد
ثلاثي الأبعاد صريح؛ القلم لا تحذير عنده) وموثّقة.
عدّاد HANDLERS لا يوضع هنا — الوالد يحدّث
العدّادات مركزيًا بعد الشرائح.
"""
import copy
import hashlib
import json
import unittest

from white_rose import gxinspect

GOOD_SHA = "12da11c4fa21625c790198f4604b88fe2afbfb1800cb581c064649c152f717ce"
BAD_SHA = "fdcf966de1775dd587023fc9b55c9d3abab378012a8f64429f5c3691b375ab60"
WARN_SHA = "a5789ea82ba79327f4562e95a8c88860a03e994175a47c3a927dbf7fafc6487e"
COMPILE_SHA = "cd41938dcddc206939997b984d61b993adff5c3667a881dcb6c0082532aa71b5"
SVG_SHA = "49549330"
MANIFEST_SHA = "9923d6cf"
EXPORT_JSON_SHA = "6830906f"
EXPORT_CSV_SHA = "93ee2d76"
PNG_SHA = "9ec2d67c2a3f43c441e95eba732d26e7b99fdf6a70f79ce5629912d03f959abc"


def bundle(mutate=None):
    data = copy.deepcopy(gxinspect.gxinspect_demo_bundle())
    if mutate is not None:
        mutate(data)
    scenes, session = data["scenes"], data["session"]
    for frame in session["storyboard"]:
        scene = next(s for s in scenes
                     if s["name"] == frame["scene"])
        frame["thumbnail_sha256"] = \
            gxinspect.gxinspect_thumbnail_hash(
                scene, frame["time_s"])
    session["model_sha256"] = \
        gxinspect.gxinspect_model_hash(
            data["title"], scenes)
    data["status"] = "completed"
    data["accepted"] = []
    data["rendered"] = gxinspect.gxinspect_compile(
        data["title"], scenes, session)
    return data


def compile_args():
    data = bundle()
    return (data["title"], data["scenes"],
            data["session"])


def report_of(data):
    return gxinspect.gxinspect_report(
        gxinspect.gxinspect_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class GxinspectCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = gxinspect.gxinspect_compile(*compile_args())
        self.assertEqual(out["sha256"], COMPILE_SHA)
        self.assertEqual(out["render_sha256"], PNG_SHA)
        self.assertEqual(out["stats"]["scenes"], 4)
        self.assertEqual(out["stats"]["objects"], 12)
        self.assertEqual(out["stats"]["layout_pass"], 12)
        self.assertEqual(out["stats"]["frames"], 540)
        self.assertEqual(out["stats"]["narration_words"],
                         41)
        self.assertTrue(out["stats"]["inspect_ready"])

    def test_units(self):
        self.assertEqual(
            gxinspect.gxinspect_overlap(
                [0, 0, 0.5, 0.5], [0.25, 0, 0.75, 0.5]),
            0.5)
        rows = gxinspect.gxinspect_scene_rows(
            gxinspect.gxinspect_demo_bundle()["scenes"])
        self.assertEqual(len(rows), 4)
        self.assertEqual(rows[0]["objects"], 3)
        narration = gxinspect.gxinspect_narration_rows(
            gxinspect.gxinspect_demo_bundle()["session"])
        self.assertEqual(narration[0]["words"], 10)
        self.assertEqual(narration[0]["wpm"], 150.0)
        self.assertEqual(gxinspect.GXINSPECT_DIMENSIONS,
                         ("2d", "3d", "mixed"))

    def test_exports_proof(self):
        pairs = (
            (gxinspect.gxinspect_svg_text, SVG_SHA),
            (gxinspect.gxinspect_manifest_text,
             MANIFEST_SHA),
            (gxinspect.gxinspect_export_json_text,
             EXPORT_JSON_SHA),
            (gxinspect.gxinspect_export_csv_text,
             EXPORT_CSV_SHA))
        for fn, want in pairs:
            digest = hashlib.sha256(
                fn(*compile_args()).encode()).hexdigest()
            self.assertTrue(digest.startswith(want), fn)

    def test_png_board(self):
        png = gxinspect.gxinspect_png_bytes(
            *compile_args())
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            gxinspect.gxinspect_compile(
                "", bundle()["scenes"])
        with self.assertRaises(ValueError):
            gxinspect.gxinspect_compile("x", [])
        with self.assertRaises(ValueError):
            gxinspect.gxinspect_compile(
                "x", bundle()["scenes"],
                width=100, height=100)

    def test_deepcopy_isolation(self):
        data = bundle()
        snapshot = copy.deepcopy(data["scenes"])
        gxinspect.gxinspect_compile(
            data["title"], data["scenes"],
            data["session"])
        self.assertEqual(data["scenes"], snapshot)


class GxinspectGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["gxinspect_ready"])

        def binary(data):
            data["session"]["licence"]["distribution"] = \
                "binary"
        bad = bundle(binary)
        bad["licence"] = "MIT"
        bad = report_of(bad)
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        def no_3d(data):
            data["scenes"][2]["dimension"] = "mixed"
        warn = report_of(bundle(no_3d))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("gxinspect-no-3d-scene",
                      warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_scenes_objects_block(self):
        def overlap(data):
            data["scenes"][0]["objects"][1]["bbox"] = \
                [0.08, 0.08, 0.92, 0.24]
        rep = report_of(bundle(overlap))
        self.assertIn("gxinspect-objects", rep["by_code"])
        rep = report_of(bundle())
        rep_data = bundle()
        rep_data["licence"] = "MIT"
        rep = report_of(rep_data)
        self.assertIn("gxinspect-licence", rep["by_code"])

    def test_layout_blocks(self):
        def margin(data):
            data["scenes"][0]["objects"][0]["bbox"] = \
                [0.01, 0.08, 0.92, 0.24]
        rep = report_of(bundle(margin))
        self.assertIn("gxinspect-layout", rep["by_code"])

        def small_text(data):
            data["scenes"][1]["objects"][0][
                "font_size"] = 12
            data["scenes"][1]["objects"][2][
                "contrast_ratio"] = 2.0
        rep = report_of(bundle(small_text))
        self.assertIn("gxinspect-layout", rep["by_code"])

    def test_storyboard_narration_timeline_block(self):
        data = bundle()
        data["session"]["storyboard"][0][
            "thumbnail_sha256"] = "0" * 64
        data["rendered"] = gxinspect.gxinspect_compile(
            data["title"], data["scenes"],
            data["session"])
        rep = report_of(data)
        self.assertIn("gxinspect-storyboard",
                      rep["by_code"])

        def wpm(data):
            data["session"]["narration"][0]["end_s"] = 1.0
            data["session"]["narration"][1][
                "start_s"] = 1.0
        rep = report_of(bundle(wpm))
        self.assertIn("gxinspect-narration", rep["by_code"])

        def timeline(data):
            data["session"]["timeline"][
                "total_frames"] = 541
        rep = report_of(bundle(timeline))
        self.assertIn("gxinspect-timeline", rep["by_code"])

        def cloud(data):
            data["session"]["render"]["cloud"] = True
        rep = report_of(bundle(cloud))
        self.assertIn("gxinspect-render", rep["by_code"])

        def binary(data):
            data["session"]["licence"]["distribution"] = \
                "binary"
        rep = report_of(bundle(binary))
        self.assertIn("gxinspect-licence-contract",
                      rep["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"]["stats"]["frames"] = 541
        rep = report_of(data)
        self.assertIn("gxinspect-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["gxinspect_verified"])

    def test_accepted_waiver(self):
        def no_3d(data):
            data["scenes"][2]["dimension"] = "mixed"
        data = bundle(no_3d)
        data["accepted"] = [{
            "code": "gxinspect-no-3d-scene",
            "reason": "2d/mixed set accepted"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [
            {"code": "gxinspect-no-3d-scene"}]
        rep = report_of(data)
        self.assertIn("gxinspect-accept-no-reason",
                      rep["by_code"])

    def test_coverage_ten(self):
        cov = gxinspect.gxinspect_coverage()
        self.assertEqual(cov["total"], 10)
        self.assertEqual(cov["enforced"], 10)
        self.assertEqual(cov["guarantees"], [
            "declared", "scenes", "objects", "layout",
            "storyboard", "narration", "timeline",
            "render", "licence", "ship"])

    def test_text_and_check(self):
        plan = gxinspect.gxinspect_plan(bundle())
        check = gxinspect.gxinspect_check(plan)
        self.assertTrue(check["ok"])
        text = gxinspect.gxinspect_text(plan)
        self.assertIn("gxinspect_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            gxinspect.gxinspect_check({})
        self.assertEqual(str(ctx.exception),
                         "not a gxinspect_plan dict")

    def test_handler_measure_and_declared(self):
        handler = gxinspect.HANDLERS["film.gxinspect"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["gxinspect_ready"])
        self.assertEqual(measured["rendered"]["sha256"],
                         COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = gxinspect.HANDLERS["film.gxinspect"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class GxinspectRegistryTests(unittest.TestCase):
    def test_registered(self):
        # عدّاد core.HANDLERS لا يُفحص هنا؛ الوالد
        # يحدّث العدّادات مركزيًا (362 بعد الشرائح).
        self.assertIn("film.gxinspect", gxinspect.HANDLERS)
        self.assertIn("film.gxinspect", gxinspect.INFO)

    def test_factory_binding(self):
        self.assertEqual(gxinspect.gxinspect_check.__name__,
                         "gxinspect_check")
        self.assertEqual(
            gxinspect.gxinspect_check.__module__,
            "white_rose.gxinspect")
        self.assertIn("gxinspect_plan",
                      gxinspect.gxinspect_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/gxinspect_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 362)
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
            report_sha(demo["gxinspect_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["gxinspect_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["gxinspect_failure"]),
            BAD_SHA)


if __name__ == "__main__":
    unittest.main()
