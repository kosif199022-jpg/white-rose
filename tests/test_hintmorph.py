"""اختبارات بوابة film.hintmorph (مورف أشكال
بتلميحات شكل).

إثبات القلم الحي نفسه (دلتا 350b3e7): دائرة 48 نقطة
مركزها (160,160) نصف قطرها 110 إلى نجمة 10 نقاط
خارجي 130 وداخلي 70 من -90 درجة، خمسة تلميحات
[[0.75,0],[0.95,0.2],[0.15,0.4],[0.35,0.6],
[0.55,0.8]] وpoints=64 وframes=9؛ حقائق القلم
معاد إنتاجها: hint_count=5 وhint_error=0.0
وself_intersections=0 ونقاط التلميح على رؤوس
النجمة في آخر إطار وأرقّ مساحة 71٪. المضيف كما
دوّنه القلم نموذج AniCraft/Animate بلا رخصة مدوّنة
قرب الكود، فالعقد contract-only بلا ادعاء رخصة.
السيئة رخصة MIT ومصيّر سحابي، والتحذيرية خاصة
بالوردة (سقف خطأ تلميح رخو؛ القلم لا تحذير عنده)
وموثّقتان. عدّاد السجل 399 يفشل وحده قبل تكامل
المنسق (الوحدة غير مسجلة في core بعد).
"""
import copy
import hashlib
import json
import math
import unittest
from unittest import mock

from white_rose import hintmorph

GOOD_SHA = "4205d1e335f6a7896e2cad36ec01f09603d93a7aafb0494521243087ae504e26"
BAD_SHA = "00fee7e1e68de1fcc3f982f928a861ac7197fde6c99d53ebe8ca1ecb9743f65d"
WARN_SHA = "db4e41a90d9d5661d72afe3558575c7c9376f16071733f61358713beee36f572"
COMPILE_SHA = "f8b210c0aa573d9dc0f4a5658aacd60c5244dfe37cf49093c4f8a47905a4ff8e"
MANIFEST_SHA = "32db6ea8"
EXPORT_JSON_SHA = "f07b2c89"
EXPORT_CSV_SHA = "d8227e61"
SPEC_SHA = "e0239b37"
SHEET_PNG_SHA = "8642c45a3e010634fc0b06d39419cbc2b23dbef63fd205d0de90bcf268d86971"
HINTS = [[0.75, 0.0], [0.95, 0.2], [0.15, 0.4],
         [0.35, 0.6], [0.55, 0.8]]


def bundle(mutate=None):
    data = copy.deepcopy(hintmorph.hintmorph_demo_bundle())
    if mutate is not None:
        mutate(data)
    try:
        data["measures"] = hintmorph.hintmorph_measure(data)
        data["outputs"] = hintmorph.hintmorph_outputs(data)
    except (ValueError, TypeError, KeyError):
        pass
    compiled = hintmorph._hintmorph_compile_bundle(data)
    data["compile_hash"] = compiled["compile_hash"]
    data["rendered"] = compiled
    data["status"] = "completed"
    data["accepted"] = []
    return data


def loose_hint(data):
    data["constraints"]["max_hint_error_x10000"] = 500


def report_of(data):
    return hintmorph.hintmorph_report(
        hintmorph.hintmorph_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class HintmorphCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = bundle()["rendered"]
        self.assertEqual(out["compile_hash"], COMPILE_SHA)
        self.assertEqual(out["hint_count"], 5)
        self.assertEqual((out["points"], out["frames"]),
                         (64, 9))
        self.assertEqual(out["hint_error_x10000"], 0)

    def test_measure_proof(self):
        m = hintmorph.hintmorph_measure(bundle())
        self.assertEqual(m["hint_count"], 5)
        self.assertEqual((m["points"], m["frames"]), (64, 9))
        self.assertEqual(m["hint_error_x10000"], 0)
        self.assertEqual(m["endpoint_error_x10000"], 0)
        self.assertEqual(m["stretch_ok"], 1)
        self.assertEqual(m["smoothstep_ok"], 1)
        self.assertEqual(m["self_intersections"], 0)
        self.assertEqual(m["area_ratio_min_x100"], 71)
        self.assertEqual(m["step_max_x10000"], 212)
        self.assertEqual((m["ink_min"], m["ink_max"]),
                         (1474, 1809))
        self.assertEqual((m["img_w"], m["img_h"]),
                         (1472, 160))

    def test_hints_pin_star_tips(self):
        data = bundle()
        sol = hintmorph.hintmorph_frames(data)
        self.assertEqual(sol["facts"]["hint_count"], 5)
        self.assertEqual(sol["facts"]["hint_error"], 0.0)
        self.assertEqual(sol["facts"]["self_intersections"], 0)
        tips = data["to"][::2]
        self.assertEqual(len(sol["hint_indices"]), 5)
        for idx in sol["hint_indices"]:
            got = sol["frames"][-1][idx]
            self.assertLess(
                min(math.hypot(got[0] - t[0],
                               got[1] - t[1]) for t in tips),
                1e-6)
            mid = sol["frames"][4][idx]
            a, b = sol["source"][idx], sol["target"][idx]
            self.assertAlmostEqual(mid[0], (a[0] + b[0]) / 2)
            self.assertAlmostEqual(mid[1], (a[1] + b[1]) / 2)

    def test_hints_override_least_travel(self):
        square = [[0, 0], [100, 0], [100, 100], [0, 100]]
        sol = hintmorph.hintmorph_morph(
            square, square, points=32, frames=5,
            hints=[[0.0, 0.5], [0.5, 0.0]])
        idx = sol["hint_indices"][0]
        self.assertEqual(sol["source"][idx], [0.0, 0.0])
        self.assertEqual(sol["target"][idx], [100.0, 100.0])
        self.assertEqual(sol["facts"]["hint_error"], 0.0)

    def test_bad_hints_raise_and_block(self):
        data = bundle()
        crossing = [[0.0, 0.0], [0.25, 0.5], [0.5, 0.25]]
        with self.assertRaises(ValueError):
            hintmorph.hintmorph_morph(
                data["from"], data["to"], hints=crossing)
        with self.assertRaises(ValueError):
            hintmorph.hintmorph_morph(
                data["from"], data["to"], hints=[[0.0, 1.5]])
        with self.assertRaises(ValueError):
            hintmorph.hintmorph_morph(
                data["from"], list(reversed(data["to"])),
                hints=HINTS)
        with self.assertRaises(ValueError):
            hintmorph.hintmorph_morph(
                data["from"], data["to"],
                hints=[[0.0, 0.0], [0.0, 0.5]])
        data["hints"] = crossing
        rep = report_of(data)
        self.assertFalse(rep["hintmorph_ready"])
        self.assertIn("hintmorph-hints", rep["by_code"])
        self.assertFalse(rep["ok"])

    def test_stretch_confinement(self):
        data = bundle()
        source, target, indices = \
            hintmorph.hintmorph_resample(
                data["from"], data["to"], 64, HINTS)
        self.assertEqual(len(source), 64)
        self.assertEqual(len(target), 64)
        # كل امتداد بين تلميحين: نقاط المصدر على كسور
        # امتدادها ونقاط الهدف على كسور مقابله فقط.
        src_fracs = sorted(h[0] for h in HINTS)
        for i, start in enumerate(indices):
            end = indices[i + 1] if i + 1 < len(indices) else 64
            self.assertGreater(end, start)
            self.assertEqual(
                source[start],
                hintmorph.hintmorph_point_at(
                    data["from"], src_fracs[i]))
        self.assertEqual(
            hintmorph.hintmorph_measure(data)["stretch_ok"], 1)

    def test_endpoints_and_smoothstep(self):
        data = bundle()
        sol = hintmorph.hintmorph_frames(data)
        self.assertEqual(sol["frames"][0], sol["source"])
        self.assertEqual(sol["frames"][-1], sol["target"])
        self.assertEqual(len(sol["frames"]), 9)
        self.assertTrue(all(len(f) == 64
                            for f in sol["frames"]))
        self.assertEqual(sol["facts"]["endpoint_error"], 0.0)
        again = hintmorph.hintmorph_frames(
            copy.deepcopy(data))
        self.assertEqual(sol["frames"], again["frames"])

    def test_exports_proof(self):
        data = bundle()
        pairs = (
            (hintmorph.hintmorph_manifest_text(data),
             MANIFEST_SHA),
            (hintmorph.hintmorph_export_json_text(data),
             EXPORT_JSON_SHA),
            (hintmorph.hintmorph_export_csv_text(data),
             EXPORT_CSV_SHA),
            (hintmorph.hintmorph_spec_text(data), SPEC_SHA))
        for text, want in pairs:
            digest = hashlib.sha256(
                text.encode()).hexdigest()
            self.assertTrue(digest.startswith(want), want)
        self.assertIn(
            "hint_count,5",
            hintmorph.hintmorph_export_csv_text(data))
        self.assertIn(
            "hints 5 points 64 frames 9 "
            "hint_error_x10000 0",
            hintmorph.hintmorph_manifest_text(data))

    def test_png_proof(self):
        data = bundle()
        blob = hintmorph.hintmorph_sheet_bytes(data)
        self.assertTrue(blob.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(blob).hexdigest(), SHEET_PNG_SHA)
        from PIL import Image
        import io
        self.assertEqual(
            Image.open(io.BytesIO(blob)).size, (1472, 160))
        self.assertEqual(
            blob, hintmorph.hintmorph_sheet_bytes(
                copy.deepcopy(data)))
        pixels = hintmorph.hintmorph_sheet_pixels(data)
        self.assertEqual((len(pixels[0]), len(pixels)),
                         (1472, 160))

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            hintmorph.hintmorph_compile("", {})
        with self.assertRaises(ValueError):
            hintmorph.hintmorph_measure({})
        data = bundle()
        with self.assertRaises(ValueError):
            hintmorph.hintmorph_morph(
                data["from"], data["to"], hints=None)
        with self.assertRaises(ValueError):
            hintmorph.hintmorph_morph(
                data["from"], data["to"], points=4,
                hints=HINTS)
        with self.assertRaises(ValueError):
            hintmorph.hintmorph_point_at(data["from"], "x")


class HintmorphGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["hintmorph_ready"])
        self.assertEqual(good["warnings"], 0)

        def cloud(data):
            data["renderer"] = "cloud-hintmorph"
        bad = bundle(cloud)
        bad["licence"] = "MIT"
        bad = report_of(bad)
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        warn = report_of(bundle(loose_hint))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("hintmorph-loose-hint",
                      warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_hints_and_measure_block(self):
        data = bundle()
        data["measures"]["hint_count"] = 4
        rep = report_of(data)
        self.assertIn("hintmorph-measure", rep["by_code"])
        self.assertFalse(rep["ok"])

        data = bundle()
        data["hints"] = [[0.0, 0.0], [0.25, 0.5],
                         [0.5, 0.25]]
        self.assertIn("hintmorph-hints",
                      report_of(data)["by_code"])

        data = bundle()
        data["to"] = list(reversed(data["to"]))
        self.assertIn("hintmorph-hints",
                      report_of(data)["by_code"])

        data = bundle()
        data["points"] = 4
        self.assertIn("hintmorph-hints",
                      report_of(data)["by_code"])

    def test_pinned_stretch_endpoints_frames_block(self):
        data = bundle()
        real = hintmorph.hintmorph_measure(data)
        for key, value, code in (
                ("hint_error_x10000", 5, "hintmorph-pinned"),
                ("stretch_ok", 0, "hintmorph-stretch"),
                ("endpoint_error_x10000", 100,
                 "hintmorph-endpoints"),
                ("smoothstep_ok", 0, "hintmorph-frames")):
            broken = dict(real, **{key: value})
            with mock.patch.object(
                    hintmorph, "hintmorph_measure",
                    return_value=broken):
                rep = report_of(data)
            self.assertIn(code, rep["by_code"])

    def test_topology_block(self):
        data = bundle()
        real = hintmorph.hintmorph_measure(data)
        for key, value in (("self_intersections", 3),
                           ("area_ratio_min_x100", 10)):
            broken = dict(real, **{key: value})
            with mock.patch.object(
                    hintmorph, "hintmorph_measure",
                    return_value=broken):
                rep = report_of(data)
            self.assertIn("hintmorph-topology",
                          rep["by_code"])
            self.assertFalse(rep["ok"])

    def test_limits_block(self):
        def many_hints(data):
            data["constraints"]["min_hints"] = 99
        rep = report_of(bundle(many_hints))
        self.assertIn("hintmorph-limits", rep["by_code"])
        self.assertFalse(rep["ok"])

        def high_area(data):
            data["constraints"]["min_area_ratio_x100"] = 99
        self.assertIn("hintmorph-limits",
                      report_of(bundle(high_area))["by_code"])

        def tight_step(data):
            data["constraints"]["max_step_x10000"] = 1
        self.assertIn("hintmorph-limits",
                      report_of(bundle(tight_step))["by_code"])

    def test_deterministic_block(self):
        data = bundle()
        real = hintmorph.hintmorph_sheet_bytes(data)
        calls = {"n": 0}

        def flaky(_bundle):
            calls["n"] += 1
            return real if calls["n"] % 2 else real + b"x"
        with mock.patch.object(
                hintmorph, "hintmorph_sheet_bytes",
                side_effect=flaky):
            rep = report_of(data)
        self.assertIn("hintmorph-deterministic",
                      rep["by_code"])

    def test_licence_local_block(self):
        def bundled(data):
            data["hintmorph_licence"]["assets_bundled"] = True
        rep = report_of(bundle(bundled))
        self.assertIn("hintmorph-licence", rep["by_code"])

        def wrong_code(data):
            data["hintmorph_licence"]["code"] = "MIT"
        rep = report_of(bundle(wrong_code))
        self.assertIn("hintmorph-licence", rep["by_code"])

        def account(data):
            data["account"] = "someone"
            data["remote_asset"] = "https://example.invalid"
        rep = report_of(bundle(account))
        self.assertIn("hintmorph-local", rep["by_code"])

    def test_outputs_and_rendered_block(self):
        data = bundle()
        data["outputs"]["sheet"]["hash"] = "0" * 64
        rep = report_of(data)
        self.assertIn("hintmorph-ship", rep["by_code"])

        data = bundle()
        data["rendered"]["hint_count"] = 99
        rep = report_of(data)
        self.assertIn("hintmorph-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["hintmorph_verified"])

    def test_accepted_waiver(self):
        data = bundle(loose_hint)
        data["accepted"] = [{
            "code": "hintmorph-loose-hint",
            "reason": "loose hint ceiling accepted"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [{
            "code": "hintmorph-loose-hint"}]
        rep = report_of(data)
        self.assertIn("hintmorph-accept-no-reason",
                      rep["by_code"])
        data["accepted"] = [{
            "code": "hintmorph-nope", "reason": "x"}]
        rep = report_of(data)
        self.assertIn("hintmorph-accept-unknown-code",
                      rep["by_code"])

    def test_coverage_twelve(self):
        cov = hintmorph.hintmorph_coverage()
        self.assertEqual(cov["total"], 12)
        self.assertEqual(cov["enforced"], 12)
        self.assertEqual(cov["guarantees"], [
            "hints", "pinned", "stretch", "endpoints",
            "frames", "topology", "measure", "limits",
            "deterministic", "licence", "local", "ship"])

    def test_text_and_check(self):
        plan = hintmorph.hintmorph_plan(bundle())
        check = hintmorph.hintmorph_check(plan)
        self.assertTrue(check["ok"])
        text = hintmorph.hintmorph_text(plan)
        self.assertIn("hintmorph_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            hintmorph.hintmorph_check({})
        self.assertEqual(str(ctx.exception),
                         "not a hintmorph_plan dict")

    def test_handler_measure_and_declared(self):
        handler = hintmorph.HANDLERS["film.hintmorph"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["hintmorph_ready"])
        self.assertEqual(
            measured["rendered"]["compile_hash"],
            COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        unwrapped = handler({"bundle": bundle()})
        self.assertEqual(unwrapped["mode"], "declared")
        self.assertTrue(unwrapped["hintmorph_ready"])

    def test_handler_rejects(self):
        handler = hintmorph.HANDLERS["film.hintmorph"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class HintmorphRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.hintmorph", hintmorph.HANDLERS)
        self.assertIn("film.hintmorph", hintmorph.INFO)
        self.assertEqual(hintmorph.CAPABILITY,
                         "film.hintmorph")
        from white_rose import core
        self.assertEqual(len(core.HANDLERS), 412)
        self.assertIn("film.hintmorph", core.HANDLERS)

    def test_factory_binding(self):
        self.assertEqual(
            hintmorph.hintmorph_check.__name__,
            "hintmorph_check")
        self.assertEqual(
            hintmorph.hintmorph_check.__module__,
            "white_rose.hintmorph")
        self.assertIn("hintmorph_plan",
                      hintmorph.hintmorph_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/hintmorph_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 399)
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
            report_sha(demo["hintmorph_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["hintmorph_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["hintmorph_failure"]), BAD_SHA)


if __name__ == "__main__":
    unittest.main()
