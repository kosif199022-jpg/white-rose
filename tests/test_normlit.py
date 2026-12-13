"""اختبارات بوابة film.normlit (خريطة نورمال وإعادة
إضاءة سبرايت من حقل ارتفاع).

مقطع إثبات القلم الحي نفسه
(normlit-dome-ridge-demo: حقل 28x20 و444 بكسل
معتم ومدى ارتفاع 251 و222 منحدر يسار و222 يمين
و38 مضيئًا وظل 39% وانقلاب مرآة 438 وصورة
168x120)؛ حقائق الإثبات معاد إنتاجها بالهاش:
التجميع والبيان وCSV والمواصفة ونورمال PNG
ومعاد إضاءته PNG كلها مطابقة لملفات القلم
المنشورة، وتصدير JSON بصيغة حزمة القلم (إعادة
تسمية normlit_licence إلى licence) بصمته مثبتة
هنا. السيئة رخصة MIT ومصيّر سحابي، والتحذيرية
خاصة بالوردة (سقف ظل رخو بأكثر من خمس نقاط؛
القلم لا تحذير عنده) وموثّقتان.
"""
import copy
import hashlib
import json
import math
import unittest
from unittest import mock

from white_rose import normlit

GOOD_SHA = "230f8e83e870e9ba45ac286adc7ced4882faeaee60156541c6e962b6b200b70e"
BAD_SHA = "8e0db4e2d78f8060ec6a80825506ab4305b93581dab4ee9c940dd37518ed7c0c"
WARN_SHA = "6863f76783cd0ccff56f681f7a983d2934c0459a30f0aa1ab3042a396533159a"
COMPILE_SHA = "9a7a884f13e1a6a1a07d1f7e82437caf6c2ea3f99fcb918535585f76127aa046"
MANIFEST_SHA = "8592b118"
EXPORT_JSON_SHA = "88cd93b1"
EXPORT_CSV_SHA = "15d7794d"
SPEC_SHA = "b922fbe3"
NORMAL_PNG_SHA = "6c37d1b9c01f4a3b1141e529cb50fe2f663b1d73255f89c76d6f74aad211308c"
RELIT_PNG_SHA = "31378f03583bcf1825a07ff85ef0e824b5aeae22c63ba36e0983e14eac209342"


def bundle(mutate=None):
    data = copy.deepcopy(normlit.normlit_demo_bundle())
    if mutate is not None:
        mutate(data)
    try:
        data["measures"] = normlit.normlit_measure(data)
        data["outputs"] = normlit.normlit_outputs(data)
    except (ValueError, TypeError, KeyError):
        pass
    compiled = normlit._normlit_compile_bundle(data)
    data["compile_hash"] = compiled["compile_hash"]
    data["rendered"] = compiled
    data["status"] = "completed"
    data["accepted"] = []
    return data


def loose_shadow(data):
    data["constraints"]["max_shadow_pct"] = 60


def report_of(data):
    return normlit.normlit_report(
        normlit.normlit_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class NormlitCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = bundle()["rendered"]
        self.assertEqual(out["compile_hash"], COMPILE_SHA)
        self.assertEqual(out["opaque"], 444)
        self.assertEqual(out["bright_pixels"], 38)
        self.assertEqual(out["shadow_pct"], 39)
        self.assertEqual(out["mirror_diff_pixels"], 438)

    def test_normals_unit_and_lean_outward(self):
        data = bundle()
        normals = normlit.normlit_normals(data)
        self.assertEqual(len(normals), 444)
        for n in normals.values():
            self.assertAlmostEqual(
                math.sqrt(sum(c * c for c in n)), 1.0,
                places=9)
            self.assertGreater(n[2], 0)
        # الجناح الغربي يميل -x والشرقي +x.
        self.assertLess(normals[(3, 10)][0], 0)
        self.assertGreater(normals[(24, 10)][0], 0)

    def test_flat_field_encodes_flat(self):
        def flat(data):
            data["heights"] = [[128] * 6 for _ in range(5)]
        px = normlit.normlit_normal_pixels(bundle(flat))
        centre = px[12][18]
        self.assertLessEqual(abs(centre[0] - 128), 2)
        self.assertLessEqual(abs(centre[1] - 128), 2)
        self.assertEqual(centre[2], 255)
        self.assertEqual(centre[3], 255)

    def test_measure_proof(self):
        m = normlit.normlit_measure(bundle())
        self.assertEqual((m["cols"], m["rows"]), (28, 20))
        self.assertEqual(m["opaque"], 444)
        self.assertEqual(m["empty"], 116)
        self.assertEqual(
            (m["height_min"], m["height_max"],
             m["height_range"]), (4, 255, 251))
        self.assertEqual(m["flat_pixels"], 0)
        self.assertEqual(
            (m["left_slopes"], m["right_slopes"]),
            (222, 222))
        self.assertEqual(m["shadow_pixels"], 171)
        self.assertEqual(
            (m["left_mean"], m["right_mean"]), (180, 374))
        self.assertEqual(m["unit_err_milli"], 0)
        self.assertEqual((m["img_w"], m["img_h"]),
                         (168, 120))

    def test_light_side_wins_and_mirror_flips(self):
        data = bundle()
        m = data["measures"]
        self.assertGreater(m["right_mean"], m["left_mean"])

        def flip(data):
            data["light"]["direction"][0] *= -1
        flipped = bundle(flip)
        fm = flipped["measures"]
        self.assertGreater(fm["left_mean"], fm["right_mean"])
        self.assertNotEqual(normlit.normlit_relit_bytes(data),
                            normlit.normlit_relit_bytes(flipped))
        # خريطة النورمال لا تعتمد على الضوء.
        self.assertEqual(normlit.normlit_normal_bytes(data),
                         normlit.normlit_normal_bytes(flipped))

    def test_alpha_and_background_preserved(self):
        data = bundle()
        for pixels in (normlit.normlit_normal_pixels(data),
                       normlit.normlit_relit_pixels(data)):
            self.assertEqual(pixels[0][0], (24, 24, 36, 255))
            self.assertEqual(len(pixels), 120)
            self.assertEqual(len(pixels[0]), 168)

    def test_exports_proof(self):
        data = bundle()
        pen = copy.deepcopy(data)
        for key in ("board", "licence", "rendered",
                    "status", "accepted"):
            pen.pop(key)
        pen["licence"] = pen.pop("normlit_licence")
        pairs = (
            (normlit.normlit_manifest_text(data),
             MANIFEST_SHA),
            (normlit.normlit_export_json_text(pen),
             EXPORT_JSON_SHA),
            (normlit.normlit_export_csv_text(data),
             EXPORT_CSV_SHA),
            (normlit.normlit_spec_text(data), SPEC_SHA))
        for text, want in pairs:
            digest = hashlib.sha256(
                text.encode()).hexdigest()
            self.assertTrue(digest.startswith(want), want)
        self.assertIn("opaque,444",
                      normlit.normlit_export_csv_text(data))
        self.assertIn(
            "opaque 444 bright 38 shadow_pct 39 "
            "mirror_diff 438",
            normlit.normlit_manifest_text(data))

    def test_png_proof(self):
        data = bundle()
        for blob, want in (
                (normlit.normlit_normal_bytes(data),
                 NORMAL_PNG_SHA),
                (normlit.normlit_relit_bytes(data),
                 RELIT_PNG_SHA)):
            self.assertTrue(blob.startswith(b"\x89PNG"))
            self.assertEqual(
                hashlib.sha256(blob).hexdigest(), want)
            from PIL import Image
            import io
            self.assertEqual(
                Image.open(io.BytesIO(blob)).size, (168, 120))
        self.assertEqual(
            normlit.normlit_normal_bytes(data),
            normlit.normlit_normal_bytes(copy.deepcopy(data)))
        self.assertEqual(
            normlit.normlit_relit_bytes(data),
            normlit.normlit_relit_bytes(copy.deepcopy(data)))

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            normlit.normlit_compile("", {})
        with self.assertRaises(ValueError):
            normlit.normlit_measure({})


class NormlitGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["normlit_ready"])

        def cloud(data):
            data["renderer"] = "cloud-normlit"
        bad = bundle(cloud)
        bad["licence"] = "MIT"
        bad = report_of(bad)
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        warn = report_of(bundle(loose_shadow))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("normlit-loose-shadow",
                      warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_normal_and_encode_block(self):
        data = bundle()
        data["measures"]["opaque"] = 443
        rep = report_of(data)
        self.assertIn("normlit-normal", rep["by_code"])
        self.assertFalse(rep["ok"])

        def bad_height(data):
            data["heights"][0][0] = 300
        with self.assertRaises(ValueError):
            normlit.normlit_measure(bundle(bad_height))

        def back_light(data):
            data["light"]["direction"] = [0.5, 0.5, -0.5]
        with self.assertRaises(ValueError):
            normlit.normlit_measure(bundle(back_light))

        def empty(data):
            data["heights"] = [[0, 0], [0, 0]]
        with self.assertRaises(ValueError):
            normlit.normlit_measure(bundle(empty))

        # منحدر باتجاه واحد فقط: لا يمين.
        def ramp(data):
            data["heights"] = [
                [10 + x * 20 for x in range(10)]
                for _ in range(6)]
        rep = report_of(bundle(ramp))
        self.assertIn("normlit-encode", rep["by_code"])

    def test_relight_and_flip_block(self):
        data = bundle()
        real = normlit.normlit_measure(data)
        broken = dict(real, bright_pixels=0)
        with mock.patch.object(
                normlit, "normlit_measure",
                return_value=broken):
            rep = report_of(data)
        self.assertIn("normlit-relight", rep["by_code"])

        broken = dict(real, mirror_diff_pixels=0,
                      right_mean=real["left_mean"])
        with mock.patch.object(
                normlit, "normlit_measure",
                return_value=broken):
            rep = report_of(data)
        self.assertIn("normlit-flip", rep["by_code"])

    def test_limits_block(self):
        def tight_shadow(data):
            data["constraints"]["max_shadow_pct"] = 10
        rep = report_of(bundle(tight_shadow))
        self.assertIn("normlit-limits", rep["by_code"])
        self.assertFalse(rep["ok"])

        def high_range(data):
            data["constraints"]["min_height_range"] = 252
        rep = report_of(bundle(high_range))
        self.assertIn("normlit-limits", rep["by_code"])

        def high_opaque(data):
            data["constraints"]["min_opaque"] = 445
        rep = report_of(bundle(high_opaque))
        self.assertIn("normlit-limits", rep["by_code"])

    def test_deterministic_block(self):
        data = bundle()
        real = normlit.normlit_normal_bytes(data)
        calls = {"n": 0}

        def flaky(_bundle):
            calls["n"] += 1
            return real if calls["n"] % 2 else real + b"x"
        with mock.patch.object(
                normlit, "normlit_normal_bytes",
                side_effect=flaky):
            rep = report_of(data)
        self.assertIn("normlit-deterministic",
                      rep["by_code"])

    def test_licence_local_block(self):
        def bundled(data):
            data["normlit_licence"]["assets_bundled"] = True
        rep = report_of(bundle(bundled))
        self.assertIn("normlit-licence", rep["by_code"])

        def wrong_code(data):
            data["normlit_licence"]["code"] = "GPL"
        rep = report_of(bundle(wrong_code))
        self.assertIn("normlit-licence", rep["by_code"])

        def account(data):
            data["account"] = "someone"
            data["remote_asset"] = "https://example.invalid"
        rep = report_of(bundle(account))
        self.assertIn("normlit-local", rep["by_code"])

    def test_outputs_and_rendered_block(self):
        data = bundle()
        data["outputs"]["normal"]["hash"] = "0" * 64
        rep = report_of(data)
        self.assertIn("normlit-ship", rep["by_code"])

        data = bundle()
        data["rendered"]["opaque"] = 99
        rep = report_of(data)
        self.assertIn("normlit-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["normlit_verified"])

    def test_accepted_waiver(self):
        data = bundle(loose_shadow)
        data["accepted"] = [{
            "code": "normlit-loose-shadow",
            "reason": "loose shadow ceiling accepted"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [{
            "code": "normlit-loose-shadow"}]
        rep = report_of(data)
        self.assertIn("normlit-accept-no-reason",
                      rep["by_code"])
        data["accepted"] = [{
            "code": "normlit-nope", "reason": "x"}]
        rep = report_of(data)
        self.assertIn("normlit-accept-unknown-code",
                      rep["by_code"])

    def test_coverage_nine(self):
        cov = normlit.normlit_coverage()
        self.assertEqual(cov["total"], 9)
        self.assertEqual(cov["enforced"], 9)
        self.assertEqual(cov["guarantees"], [
            "normal", "encode", "relight", "flip",
            "limits", "deterministic", "licence",
            "local", "ship"])

    def test_text_and_check(self):
        plan = normlit.normlit_plan(bundle())
        check = normlit.normlit_check(plan)
        self.assertTrue(check["ok"])
        text = normlit.normlit_text(plan)
        self.assertIn("normlit_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            normlit.normlit_check({})
        self.assertEqual(str(ctx.exception),
                         "not a normlit_plan dict")

    def test_handler_measure_and_declared(self):
        handler = normlit.HANDLERS["film.normlit"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["normlit_ready"])
        self.assertEqual(
            measured["rendered"]["compile_hash"],
            COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        unwrapped = handler({"bundle": bundle()})
        self.assertEqual(unwrapped["mode"], "declared")
        self.assertTrue(unwrapped["normlit_ready"])

    def test_handler_rejects(self):
        handler = normlit.HANDLERS["film.normlit"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class NormlitRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.normlit", normlit.HANDLERS)
        self.assertIn("film.normlit", normlit.INFO)
        self.assertEqual(normlit.CAPABILITY, "film.normlit")
        from white_rose import core
        self.assertEqual(len(core.HANDLERS), 407)
        self.assertIn("film.normlit", core.HANDLERS)

    def test_factory_binding(self):
        self.assertEqual(normlit.normlit_check.__name__,
                         "normlit_check")
        self.assertEqual(normlit.normlit_check.__module__,
                         "white_rose.normlit")
        self.assertIn("normlit_plan",
                      normlit.normlit_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/normlit_demo.json",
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
            report_sha(demo["normlit_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["normlit_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["normlit_failure"]), BAD_SHA)


if __name__ == "__main__":
    unittest.main()
