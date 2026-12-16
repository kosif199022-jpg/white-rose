"""اختبارات بوابة film.poselib (مكتبة وضعيات
مسماة لهيكل عظمي).

مقطع إثبات القلم الحي نفسه
(poselib-figure-demo: 12 عظمة و4 أزواج و4 وضعيات
و21 دلالة و7 لقطات وخطأ انعكاس صفر وانتشار 7949
ومدى 8397 وحبر 871-1006 وورقة 1004x150)؛ حقائق
الإثبات معاد إنتاجها بالهاش: التجميع والبيان وCSV
والمواصفة وورقة PNG كلها مطابقة لملفات القلم
المنشورة، وتصدير JSON بصيغة حزمة القلم بعد إعادة
تسمية poselib_licence إلى licence. تقرير القلم
(poselib_report.json) بصيغته القديمة لا يُعاد
حرفيًا: تقرير الوردة بصيغة البوابة المشتركة،
لكن قياساته وحقائقه نفسها. السيئة رخصة MIT
ومصيّر سحابي، والتحذيرية خاصة بالوردة (سقف
انعكاس رخو؛ القلم لا تحذير عنده) وموثّقتان.
"""
import copy
import hashlib
import json
import unittest
from unittest import mock

from white_rose import poselib

GOOD_SHA = "592fc6a20c31bcf5713e4616d9ee75d4fbbcb6b9d6d79f2acb9ce13b674f9c26"
BAD_SHA = "90fa0df654721cb78c13451d63b8e07ac221d639875b97f63a7a371000741d31"
WARN_SHA = "54fc45dddad6a9079925f721ea02727060ffe72c2258532a05f6a7cc4c8ac799"
COMPILE_SHA = "d64c2325351507426345f2fe36c4e7d55d5b6fc7e2ddb83f7284146530f54519"
MANIFEST_SHA = "f92f699c"
EXPORT_JSON_SHA = "6e8a9246"
EXPORT_CSV_SHA = "34aac433"
SPEC_SHA = "3235c24e"
SHEET_PNG_SHA = "5e1369a3e0f78dce4ff09a9bdc0239dc70f1bc1da12209efbf601e84a01c79fb"


def bundle(mutate=None):
    data = copy.deepcopy(poselib.poselib_demo_bundle())
    if mutate is not None:
        mutate(data)
    try:
        data["measures"] = poselib.poselib_measure(data)
        data["outputs"] = poselib.poselib_outputs(data)
    except (ValueError, TypeError, KeyError):
        pass
    compiled = poselib._poselib_compile_bundle(data)
    data["compile_hash"] = compiled["compile_hash"]
    data["rendered"] = compiled
    data["status"] = "completed"
    data["accepted"] = []
    return data


def loose_mirror(data):
    data["constraints"]["max_mirror_err_x100"] = 500


def report_of(data):
    return poselib.poselib_report(
        poselib.poselib_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class PoselibCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = bundle()["rendered"]
        self.assertEqual(out["compile_hash"], COMPILE_SHA)
        self.assertEqual(out["poses"], 4)
        self.assertEqual(out["shots"], 7)
        self.assertEqual(out["mirror_err_x100"], 0)

    def test_measure_proof(self):
        m = poselib.poselib_measure(bundle())
        self.assertEqual((m["bones"], m["pairs"]), (12, 4))
        self.assertEqual((m["poses"], m["shots"]), (4, 7))
        self.assertEqual(m["deltas_total"], 21)
        self.assertEqual(m["identity_ok"], 1)
        self.assertEqual(m["blend_ok"], 1)
        self.assertEqual(m["mask_ok"], 1)
        self.assertEqual(m["mirror_err_x100"], 0)
        self.assertEqual(m["spread_max_x100"], 7949)
        self.assertEqual(m["reach_max_x100"], 8397)
        self.assertEqual((m["ink_min"], m["ink_max"]),
                         (871, 1006))
        self.assertEqual((m["img_w"], m["img_h"]),
                         (1004, 150))

    def test_apply_mix_and_mask(self):
        data = bundle()
        setup = poselib.poselib_apply(data, "wave", 0)
        full = poselib.poselib_apply(data, "wave", 1)
        half = poselib.poselib_apply(data, "wave", 0.5)
        self.assertEqual(setup["upperarm_r"], 110)
        self.assertEqual(full["upperarm_r"], -25)
        self.assertEqual(half["upperarm_r"], 42.5)
        masked = poselib.poselib_apply(
            data, "wave", 1,
            mask=["upperarm_r", "forearm_r"])
        self.assertEqual(masked["head"], setup["head"])
        self.assertEqual(masked["chest"], setup["chest"])
        self.assertEqual(masked["upperarm_r"],
                         full["upperarm_r"])

    def test_blend_and_mirror_joints(self):
        data = bundle()
        self.assertEqual(
            poselib.poselib_blend(data, "wave", "bow", 0),
            poselib.poselib_apply(data, "wave"))
        self.assertEqual(
            poselib.poselib_blend(data, "wave", "bow", 1),
            poselib.poselib_apply(data, "bow"))
        wave = poselib.poselib_joints(
            data, poselib.poselib_apply(data, "wave"))
        mirror = poselib.poselib_joints(
            data, poselib.poselib_mirror(data, "wave"))
        self.assertAlmostEqual(mirror["forearm_l"][1][0],
                               -wave["forearm_r"][1][0])
        self.assertAlmostEqual(mirror["forearm_l"][1][1],
                               wave["forearm_r"][1][1])
        self.assertAlmostEqual(mirror["head"][1][0],
                               -wave["head"][1][0])
        self.assertAlmostEqual(mirror["head"][1][1],
                               wave["head"][1][1])

    def test_fk_segments_follow_hierarchy(self):
        data = bundle()
        joints = poselib.poselib_joints(
            data, poselib.poselib_apply(data, "wave", 0))
        self.assertEqual(joints["hips"][0], (0.0, 0.0))
        for bone in data["bones"]:
            start, end = joints[bone["name"]]
            length = ((end[0] - start[0]) ** 2
                      + (end[1] - start[1]) ** 2) ** 0.5
            self.assertAlmostEqual(length, bone["length"])
            if bone["parent"] is not None:
                self.assertEqual(
                    start, joints[bone["parent"]][1])

    def test_exports_proof(self):
        data = bundle()
        pen = copy.deepcopy(data)
        for key in ("board", "licence", "rendered",
                    "status", "accepted"):
            pen.pop(key)
        pen["licence"] = pen.pop("poselib_licence")
        pairs = (
            (poselib.poselib_manifest_text(data),
             MANIFEST_SHA),
            (poselib.poselib_export_json_text(pen),
             EXPORT_JSON_SHA),
            (poselib.poselib_export_csv_text(data),
             EXPORT_CSV_SHA),
            (poselib.poselib_spec_text(data), SPEC_SHA))
        for text, want in pairs:
            digest = hashlib.sha256(
                text.encode()).hexdigest()
            self.assertTrue(digest.startswith(want), want)
        self.assertIn("poses,4",
                      poselib.poselib_export_csv_text(data))
        self.assertIn("poses 4 shots 7 mirror_err_x100 0",
                      poselib.poselib_manifest_text(data))

    def test_png_proof(self):
        data = bundle()
        blob = poselib.poselib_sheet_bytes(data)
        self.assertTrue(blob.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(blob).hexdigest(), SHEET_PNG_SHA)
        from PIL import Image
        import io
        self.assertEqual(
            Image.open(io.BytesIO(blob)).size, (1004, 150))
        self.assertEqual(
            blob, poselib.poselib_sheet_bytes(
                copy.deepcopy(data)))
        tile = poselib.poselib_shot_pixels(data, "wave")
        self.assertEqual((len(tile[0]), len(tile)),
                         (140, 150))

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            poselib.poselib_compile("", {})
        with self.assertRaises(ValueError):
            poselib.poselib_measure({})
        with self.assertRaises(ValueError):
            poselib.poselib_apply(bundle(), "nope")
        with self.assertRaises(ValueError):
            poselib.poselib_apply(bundle(), "wave", 2)


class PoselibGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["poselib_ready"])
        self.assertEqual(good["warnings"], 0)

        def cloud(data):
            data["renderer"] = "cloud-poselib"
        bad = bundle(cloud)
        bad["licence"] = "MIT"
        bad = report_of(bad)
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        warn = report_of(bundle(loose_mirror))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("poselib-loose-mirror",
                      warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_library_and_measure_block(self):
        data = bundle()
        data["measures"]["poses"] = 3
        rep = report_of(data)
        self.assertIn("poselib-measure", rep["by_code"])
        self.assertFalse(rep["ok"])

        data = bundle()
        data["poses"][0]["deltas"]["nope"] = 10
        rep = report_of(data)
        self.assertIn("poselib-library", rep["by_code"])
        self.assertFalse(rep["ok"])

        data = bundle()
        data["bones"][1]["parent"] = "ghost"
        self.assertIn("poselib-library",
                      report_of(data)["by_code"])

        data = bundle()
        data["shots"][0]["mix"] = 2
        self.assertIn("poselib-library",
                      report_of(data)["by_code"])

        data = bundle()
        data["poses"][1]["name"] = "wave"
        self.assertIn("poselib-library",
                      report_of(data)["by_code"])

    def test_apply_blend_mask_block(self):
        data = bundle()
        real = poselib.poselib_measure(data)
        for key, code in (("identity_ok", "poselib-apply"),
                          ("blend_ok", "poselib-blend"),
                          ("mask_ok", "poselib-mask")):
            broken = dict(real, **{key: 0})
            with mock.patch.object(
                    poselib, "poselib_measure",
                    return_value=broken):
                rep = report_of(data)
            self.assertIn(code, rep["by_code"])

    def test_mirror_and_fk_block(self):
        def asymmetric(data):
            for bone in data["bones"]:
                if bone["name"] == "upperarm_r":
                    bone["angle"] = 100
        rep = report_of(bundle(asymmetric))
        self.assertIn("poselib-mirror", rep["by_code"])
        self.assertFalse(rep["ok"])

        data = bundle()
        real = poselib.poselib_joints(
            data, poselib.poselib_apply(data, "wave", 0))
        broken = dict(real)
        start, end = broken["head"]
        broken["head"] = (start, (end[0] + 5, end[1]))
        with mock.patch.object(
                poselib, "poselib_joints",
                return_value=broken):
            rep = report_of(data)
        self.assertIn("poselib-fk", rep["by_code"])

    def test_limits_block(self):
        def many_poses(data):
            data["constraints"]["min_poses"] = 99
        rep = report_of(bundle(many_poses))
        self.assertIn("poselib-limits", rep["by_code"])
        self.assertFalse(rep["ok"])

        def many_shots(data):
            data["constraints"]["min_shots"] = 99
        rep = report_of(bundle(many_shots))
        self.assertIn("poselib-limits", rep["by_code"])

    def test_deterministic_block(self):
        data = bundle()
        real = poselib.poselib_sheet_bytes(data)
        calls = {"n": 0}

        def flaky(_bundle):
            calls["n"] += 1
            return real if calls["n"] % 2 else real + b"x"
        with mock.patch.object(
                poselib, "poselib_sheet_bytes",
                side_effect=flaky):
            rep = report_of(data)
        self.assertIn("poselib-deterministic",
                      rep["by_code"])

    def test_licence_local_block(self):
        def bundled(data):
            data["poselib_licence"]["assets_bundled"] = True
        rep = report_of(bundle(bundled))
        self.assertIn("poselib-licence", rep["by_code"])

        def wrong_code(data):
            data["poselib_licence"]["code"] = "GPL"
        rep = report_of(bundle(wrong_code))
        self.assertIn("poselib-licence", rep["by_code"])

        def account(data):
            data["account"] = "someone"
            data["remote_asset"] = "https://example.invalid"
        rep = report_of(bundle(account))
        self.assertIn("poselib-local", rep["by_code"])

    def test_outputs_and_rendered_block(self):
        data = bundle()
        data["outputs"]["sheet"]["hash"] = "0" * 64
        rep = report_of(data)
        self.assertIn("poselib-ship", rep["by_code"])

        data = bundle()
        data["rendered"]["poses"] = 99
        rep = report_of(data)
        self.assertIn("poselib-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["poselib_verified"])

    def test_accepted_waiver(self):
        data = bundle(loose_mirror)
        data["accepted"] = [{
            "code": "poselib-loose-mirror",
            "reason": "loose mirror ceiling accepted"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [{
            "code": "poselib-loose-mirror"}]
        rep = report_of(data)
        self.assertIn("poselib-accept-no-reason",
                      rep["by_code"])
        data["accepted"] = [{
            "code": "poselib-nope", "reason": "x"}]
        rep = report_of(data)
        self.assertIn("poselib-accept-unknown-code",
                      rep["by_code"])

    def test_coverage_twelve(self):
        cov = poselib.poselib_coverage()
        self.assertEqual(cov["total"], 12)
        self.assertEqual(cov["enforced"], 12)
        self.assertEqual(cov["guarantees"], [
            "library", "apply", "mask", "blend",
            "mirror", "fk", "measure", "limits",
            "deterministic", "licence", "local", "ship"])

    def test_text_and_check(self):
        plan = poselib.poselib_plan(bundle())
        check = poselib.poselib_check(plan)
        self.assertTrue(check["ok"])
        text = poselib.poselib_text(plan)
        self.assertIn("poselib_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            poselib.poselib_check({})
        self.assertEqual(str(ctx.exception),
                         "not a poselib_plan dict")

    def test_handler_measure_and_declared(self):
        handler = poselib.HANDLERS["film.poselib"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["poselib_ready"])
        self.assertEqual(
            measured["rendered"]["compile_hash"],
            COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        unwrapped = handler({"bundle": bundle()})
        self.assertEqual(unwrapped["mode"], "declared")
        self.assertTrue(unwrapped["poselib_ready"])

    def test_handler_rejects(self):
        handler = poselib.HANDLERS["film.poselib"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class PoselibRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.poselib", poselib.HANDLERS)
        self.assertIn("film.poselib", poselib.INFO)
        self.assertEqual(poselib.CAPABILITY, "film.poselib")
        from white_rose import core
        self.assertEqual(len(core.HANDLERS), 446)
        self.assertIn("film.poselib", core.HANDLERS)

    def test_factory_binding(self):
        self.assertEqual(poselib.poselib_check.__name__,
                         "poselib_check")
        self.assertEqual(poselib.poselib_check.__module__,
                         "white_rose.poselib")
        self.assertIn("poselib_plan",
                      poselib.poselib_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/poselib_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 394)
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
            report_sha(demo["poselib_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["poselib_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["poselib_failure"]), BAD_SHA)


if __name__ == "__main__":
    unittest.main()
