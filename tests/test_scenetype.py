"""اختبارات بوابة film.scenetype (مشهد مُنمّط واحد).

مقطع إثبات القلم الحي نفسه (scenetype-harbour-demo:
4 عقد و8 ثوانٍ و3 محركات و240 إطارًا ورقعتان)؛
حقائق الإثبات معاد إنتاجها بالهاش: التجميع وSVG
والبيان وتصدير JSON بصيغة حزمة القلم وCSV
ولوحة PNG كلها مطابقة لملفات القلم المنشورة.
السيئة رخصة Apache-2.0 وانحراف بكسل في محرك،
والتحذيرية خاصة بالوردة (لا رقع معلنة؛ القلم لا
تحذير عنده) وموثّقتان. blob 67579a96 عند c15314a.
"""
import copy
import hashlib
import json
import unittest

from white_rose import scenetype

GOOD_SHA = "d790d9566536ed19659a7edccffb8793b227b3a0a3dea4019d9444363cefa7af"
BAD_SHA = "81b302c0909e6bc207c44c9a0e946d93471564e8a94240cb509e45b072faceb6"
WARN_SHA = "d03dd66e6037f7735b44734dc15d459a1f5cef37102ebdd04e4fedb3422c0c57"
COMPILE_SHA = "2901f9969efda433625ebbad673db8aa9ec0a74351a55866e0c448c6c6b11efe"
SVG_SHA = "0bd2d6d0"
MANIFEST_SHA = "7b0490c7"
EXPORT_JSON_SHA = "da7b356d"
EXPORT_CSV_SHA = "d69fd841"
PNG_SHA = "83e9c507ad5cd11d1855896bc34fa41608bcea91ca249af6bc3fdb48425c6b84"


def bundle(mutate=None):
    data = copy.deepcopy(scenetype.scenetype_demo_bundle())
    if mutate is not None:
        mutate(data)
    compiled = scenetype._scenetype_compile_bundle(data)
    data["compile_hash"] = compiled["compile_hash"]
    data["rendered"] = compiled
    data["status"] = "completed"
    data["accepted"] = []
    return data


def report_of(data):
    return scenetype.scenetype_report(
        scenetype.scenetype_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class ScenetypeCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = bundle()["rendered"]
        self.assertEqual(out["compile_hash"], COMPILE_SHA)
        self.assertEqual(out["nodes"], 4)
        self.assertEqual(out["duration_s"], 8.0)
        self.assertEqual(out["patches"], 2)
        self.assertEqual(out["backends"], [
            "webgpu-local", "webgl2-local", "native-local"])

    def test_units(self):
        data = bundle()
        self.assertEqual(
            scenetype.scenetype_validate(data["scene"]), [])
        self.assertEqual(
            scenetype.scenetype_sample(data["scene"], "boat", 2.0),
            [0.0, 0.35, 0.0])
        landed = scenetype.scenetype_apply_patches(
            data["base_scene"], data["patches"])
        self.assertEqual(
            scenetype.scenetype_scene_hash(landed),
            scenetype.scenetype_scene_hash(data["scene"]))

    def test_exports_proof(self):
        data = bundle()
        pen = {k: v for k, v in data.items()
               if k not in ("board", "licence", "rendered",
                            "status", "accepted")}
        pairs = (
            (scenetype.scenetype_svg_text(data), SVG_SHA),
            (scenetype.scenetype_manifest_text(data),
             MANIFEST_SHA),
            (scenetype.scenetype_export_json_text(pen),
             EXPORT_JSON_SHA),
            (scenetype.scenetype_export_csv_text(data),
             EXPORT_CSV_SHA))
        for text, want in pairs:
            digest = hashlib.sha256(
                text.encode()).hexdigest()
            self.assertTrue(digest.startswith(want), want)

    def test_png_board(self):
        png = scenetype.scenetype_png_bytes(bundle())
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            scenetype.scenetype_compile("", {})
        with self.assertRaises(ValueError):
            scenetype.scenetype_sample(
                bundle()["scene"], "ghost", 1.0)
        with self.assertRaises(ValueError):
            scenetype.scenetype_apply_patches(
                {}, [{"seq": 1, "ops": [
                    {"op": "delete", "path": ["nodes"]}]}])

    def test_deepcopy_isolation(self):
        data = bundle()
        snapshot = copy.deepcopy(data["scene"])
        scenetype._scenetype_compile_bundle(data)
        scenetype.scenetype_apply_patches(
            data["base_scene"], data["patches"])
        self.assertEqual(data["scene"], snapshot)


class ScenetypeGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["scenetype_ready"])

        def drift(data):
            data["renders"][1]["frames"][7] = "0" * 64
        bad = bundle(drift)
        bad["licence"] = "Apache-2.0"
        bad = report_of(bad)
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        def no_patches(data):
            data["patches"] = []
            data["base_scene"] = copy.deepcopy(data["scene"])
        warn = report_of(bundle(no_patches))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("scenetype-no-patches", warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_typed_fixes_patch_block(self):
        def typo(data):
            data["scene"]["nodes"][0]["materail"] = "clay"
            data["scene"]["nodes"][0]["material"] = "crome"
            data["base_scene"] = copy.deepcopy(data["scene"])
            data["patches"] = []
        rep = report_of(bundle(typo))
        self.assertIn("scenetype-typed", rep["by_code"])
        fixes = [f["message"] for f in rep["findings"]
                 if f["code"] == "scenetype-typed"]
        self.assertTrue(any("'material'" in m for m in fixes))
        self.assertTrue(any("'chrome'" in m for m in fixes))

        def no_fix(data):
            data["draft_errors"][0]["fix"] = ""
        rep = report_of(bundle(no_fix))
        self.assertIn("scenetype-fixes", rep["by_code"])

        def miss(data):
            data["patches"][0]["ops"][0]["value"] = "glass"
        rep = report_of(bundle(miss))
        self.assertIn("scenetype-patch", rep["by_code"])

    def test_deterministic_loop_assets_block(self):
        def drift(data):
            data["renders"][1]["frames"][7] = "0" * 64
        rep = report_of(bundle(drift))
        self.assertIn("scenetype-deterministic", rep["by_code"])

        def swapped(data):
            data["loop"][0], data["loop"][2] = \
                data["loop"][2], data["loop"][0]
        rep = report_of(bundle(swapped))
        self.assertIn("scenetype-loop", rep["by_code"])

        def remote(data):
            data["assets"][0]["file"] = \
                "https://cdn.example/Amiri.ttf"
        rep = report_of(bundle(remote))
        self.assertIn("scenetype-assets", rep["by_code"])

        def hosted(data):
            data["renderer"] = "hosted-paid"
        rep = report_of(bundle(hosted))
        self.assertIn("scenetype-local", rep["by_code"])

    def test_licence_block(self):
        data = bundle()
        data["licence"] = "Apache-2.0"
        rep = report_of(data)
        self.assertIn("scenetype-licence", rep["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"]["nodes"] = 99
        rep = report_of(data)
        self.assertIn("scenetype-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["scenetype_verified"])

    def test_accepted_waiver(self):
        def no_patches(data):
            data["patches"] = []
            data["base_scene"] = copy.deepcopy(data["scene"])
        data = bundle(no_patches)
        data["accepted"] = [{
            "code": "scenetype-no-patches",
            "reason": "whole-scene bundle accepted"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [{"code": "scenetype-no-patches"}]
        rep = report_of(data)
        self.assertIn("scenetype-accept-no-reason",
                      rep["by_code"])

    def test_coverage_eight(self):
        cov = scenetype.scenetype_coverage()
        self.assertEqual(cov["total"], 8)
        self.assertEqual(cov["enforced"], 8)
        self.assertEqual(cov["guarantees"], [
            "typed", "fixes", "patch", "deterministic",
            "loop", "assets", "local", "ship"])

    def test_text_and_check(self):
        plan = scenetype.scenetype_plan(bundle())
        check = scenetype.scenetype_check(plan)
        self.assertTrue(check["ok"])
        text = scenetype.scenetype_text(plan)
        self.assertIn("scenetype_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            scenetype.scenetype_check({})
        self.assertEqual(str(ctx.exception),
                         "not a scenetype_plan dict")

    def test_handler_measure_and_declared(self):
        handler = scenetype.HANDLERS["film.scenetype"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["scenetype_ready"])
        self.assertEqual(
            measured["rendered"]["compile_hash"], COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        wrapped = handler({"bundle": bundle()})
        self.assertEqual(wrapped["mode"], "declared")

    def test_handler_rejects(self):
        handler = scenetype.HANDLERS["film.scenetype"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class ScenetypeRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.scenetype", scenetype.HANDLERS)
        self.assertIn("film.scenetype", scenetype.INFO)

    def test_factory_binding(self):
        self.assertEqual(scenetype.scenetype_check.__name__,
                         "scenetype_check")
        self.assertEqual(scenetype.scenetype_check.__module__,
                         "white_rose.scenetype")
        self.assertIn("scenetype_plan",
                      scenetype.scenetype_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/scenetype_demo.json",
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
            report_sha(demo["scenetype_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["scenetype_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["scenetype_failure"]), BAD_SHA)


if __name__ == "__main__":
    unittest.main()
