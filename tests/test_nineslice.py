"""اختبارات بوابة film.nineslice (تصيير تساعي
الشرائح للرموز).

لوحة إثبات القلم الحي الاصطناعية نفسها
(nineslice-panel-demo: رمز 90x60 خلفية
(245,238,220,255) وحدود 8 بكسلات
(122,31,43,255) ومركز (201,162,39,255) في
[24:36,39:51]، هوامش [12,12,12,12]، أحجام
[[90,60],[220,60],[220,150]]،
corners_identical=true كما تقرير القلم)؛
القياسات والهاشات هنا معادة بالدوال نفسها
ومثبّتة من تشغيل فعلي. السيئة رخصة MIT
ومصيّر سحابي، والتحذيرية خاصة بالوردة (سقف
تمدد مركز رخو؛ القلم لا تحذير عنده)
وموثّقتان. اختبار عدّ السجل يتوقع 399 بعد
تكامل المنسق؛ قبله يفشل وحده.
"""
import copy
import hashlib
import json
import unittest
from unittest import mock

from white_rose import nineslice

GOOD_SHA = "0232be2be58dff5430b160ce9b94a37863351850d451eb664140e6607340362e"
BAD_SHA = "abbddd81fffc61e7533f0d9c86be54725b55b143f74a0b4ef1cca1fcb1f5188d"
WARN_SHA = "a02f3a769056a164b973983ff819596f8eadc73a98fe5cbb2fe96e8d7ea38c97"
COMPILE_SHA = "a54065f7b00223f41046ed39bf3dd2cefc29e1304c50ff68f294ca65d21616a2"
MANIFEST_SHA = "fa1a9fc4"
EXPORT_JSON_SHA = "f5ba7201"
EXPORT_CSV_SHA = "e9c90cc3"
SPEC_SHA = "21d8d151"
SHEET_PNG_SHA = "73c4767a93f0981f85807f54e3410de0f662a82c6eaf00b9b0f4ed47541834d8"


def bundle(mutate=None):
    data = copy.deepcopy(nineslice.nineslice_demo_bundle())
    if mutate is not None:
        mutate(data)
    try:
        data["measures"] = nineslice.nineslice_measure(data)
        data["outputs"] = nineslice.nineslice_outputs(data)
    except (ValueError, TypeError, KeyError):
        pass
    compiled = nineslice._nineslice_compile_bundle(data)
    data["compile_hash"] = compiled["compile_hash"]
    data["rendered"] = compiled
    data["status"] = "completed"
    data["accepted"] = []
    return data


def loose_scale(data):
    data["constraints"]["max_centre_scale_x100"] = 900


def report_of(data):
    return nineslice.nineslice_report(
        nineslice.nineslice_gate_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class NinesliceCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = bundle()["rendered"]
        self.assertEqual(out["compile_hash"], COMPILE_SHA)
        self.assertEqual(out["sizes"], 3)
        self.assertEqual(out["corners_identical"], 1)
        self.assertEqual(out["centre_scale_max_x100"], 350)

    def test_measure_proof(self):
        m = nineslice.nineslice_measure(bundle())
        self.assertEqual((m["src_w"], m["src_h"]), (90, 60))
        self.assertEqual((m["rects"], m["sizes"]), (5, 3))
        self.assertEqual(m["regions"], 9)
        self.assertEqual(m["corners_identical"], 1)
        self.assertEqual(m["edges_ok"], 1)
        self.assertEqual(m["centre_ok"], 1)
        self.assertEqual(m["identity_ok"], 1)
        self.assertEqual(m["crush_refused"], 1)
        self.assertEqual(m["centre_scale_min_x100"], 100)
        self.assertEqual(m["centre_scale_max_x100"], 350)
        self.assertEqual(m["rendered_pixels"], 51600)
        self.assertEqual(m["colours"], 4)
        self.assertEqual((m["sheet_w"], m["sheet_h"]),
                         (538, 150))

    def test_plan_regions(self):
        plan = nineslice.nineslice_plan(
            (100, 80), (10, 10, 10, 10), (200, 80))
        self.assertEqual(len(plan["regions"]), 9)
        self.assertEqual(plan["centre_scale"], [2.25, 1.0])
        corner = plan["regions"][0]
        centre = plan["regions"][4]
        self.assertEqual(corner["kind"], "corner")
        self.assertEqual(corner["dst"], [0, 0, 10, 10])
        self.assertEqual(centre["kind"], "centre")
        self.assertEqual(centre["dst"], [10, 10, 190, 70])
        kinds = [r["kind"] for r in plan["regions"]]
        self.assertEqual(
            (kinds.count("corner"), kinds.count("edge"),
             kinds.count("centre")), (4, 4, 1))

    def test_corners_identical_measured(self):
        data = bundle()
        sprite = nineslice.nineslice_sprite_pixels(data)
        for size in data["sizes"]:
            rendered = nineslice.nineslice_render_pixels(
                data, size)
            self.assertEqual(
                (len(rendered[0]), len(rendered)),
                tuple(size))
            for rows_r, rows_s in (
                    (rendered[:12], sprite[:12]),
                    (rendered[-12:], sprite[-12:])):
                for row_r, row_s in zip(rows_r, rows_s):
                    self.assertEqual(row_r[:12], row_s[:12])
                    self.assertEqual(row_r[-12:], row_s[-12:])
        big = nineslice.nineslice_render_pixels(
            data, [220, 150])
        self.assertEqual(big[75][110], (201, 162, 39, 255))
        self.assertEqual(
            sum(px == (201, 162, 39, 255)
                for row in big for px in row), 1470)

    def test_identity_and_stretch(self):
        data = bundle()
        sprite = nineslice.nineslice_sprite_pixels(data)
        self.assertEqual(
            nineslice.nineslice_render_pixels(data, [90, 60]),
            sprite)
        plan = nineslice.nineslice_plan(
            (90, 60), [12, 12, 12, 12], [220, 150])
        top_edge = plan["regions"][1]
        left_edge = plan["regions"][3]
        centre = plan["regions"][4]
        # الحافة العليا: ارتفاع ثابت وعرض ممدود؛
        # اليسرى عكسها؛ المركز ممدود على المحورين.
        self.assertEqual(
            (top_edge["dst"][2] - top_edge["dst"][0],
             top_edge["dst"][3] - top_edge["dst"][1]),
            (196, 12))
        self.assertEqual(
            (left_edge["dst"][2] - left_edge["dst"][0],
             left_edge["dst"][3] - left_edge["dst"][1]),
            (12, 126))
        self.assertEqual(
            (centre["dst"][2] - centre["dst"][0],
             centre["dst"][3] - centre["dst"][1]),
            (196, 126))

    def test_crush_refused(self):
        with self.assertRaises(ValueError):
            nineslice.nineslice_plan(
                (90, 60), (12, 12, 12, 12), (20, 60))
        with self.assertRaises(ValueError):
            nineslice.nineslice_render_pixels(
                bundle(), [220, 20])
        data = bundle()
        data["sizes"] = [[20, 60]]
        rep = report_of(data)
        self.assertIn("nineslice-crush", rep["by_code"])
        self.assertFalse(rep["ok"])

    def test_exports_proof(self):
        data = bundle()
        pairs = (
            (nineslice.nineslice_manifest_text(data),
             MANIFEST_SHA),
            (nineslice.nineslice_export_json_text(data),
             EXPORT_JSON_SHA),
            (nineslice.nineslice_export_csv_text(data),
             EXPORT_CSV_SHA),
            (nineslice.nineslice_spec_text(data), SPEC_SHA))
        for text, want in pairs:
            digest = hashlib.sha256(
                text.encode()).hexdigest()
            self.assertTrue(digest.startswith(want), want)
        self.assertIn(
            "corners_identical,1",
            nineslice.nineslice_export_csv_text(data))
        self.assertIn(
            "sizes 3 corners_identical 1 "
            "centre_scale_max_x100 350",
            nineslice.nineslice_manifest_text(data))

    def test_png_proof(self):
        data = bundle()
        blob = nineslice.nineslice_sheet_bytes(data)
        self.assertTrue(blob.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(blob).hexdigest(), SHEET_PNG_SHA)
        from PIL import Image
        import io
        self.assertEqual(
            Image.open(io.BytesIO(blob)).size, (538, 150))
        self.assertEqual(
            blob, nineslice.nineslice_sheet_bytes(
                copy.deepcopy(data)))

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            nineslice.nineslice_compile("", {})
        with self.assertRaises(ValueError):
            nineslice.nineslice_measure({})
        with self.assertRaises(ValueError):
            nineslice.nineslice_plan(
                (20, 20), (10, 0, 10, 0), (100, 100))
        with self.assertRaises(ValueError):
            nineslice.nineslice_plan(
                (90, 60), (12, 12, 12), (220, 60))


class NinesliceGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["nineslice_ready"])
        self.assertEqual(good["warnings"], 0)

        def cloud(data):
            data["renderer"] = "cloud-nineslice"
        bad = bundle(cloud)
        bad["licence"] = "MIT"
        bad = report_of(bad)
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        warn = report_of(bundle(loose_scale))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("nineslice-loose-scale",
                      warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_plan_and_measure_block(self):
        data = bundle()
        data["measures"]["sizes"] = 2
        rep = report_of(data)
        self.assertIn("nineslice-measure", rep["by_code"])
        self.assertFalse(rep["ok"])

        data = bundle()
        data["margins"] = [45, 12, 45, 12]
        self.assertIn("nineslice-plan",
                      report_of(data)["by_code"])

        data = bundle()
        data["sprite"]["rects"][0]["x"] = 95
        self.assertIn("nineslice-plan",
                      report_of(data)["by_code"])

        data = bundle()
        data["sizes"] = [[90, 60], [90, 60]]
        self.assertIn("nineslice-plan",
                      report_of(data)["by_code"])

    def test_corners_stretch_identity_block(self):
        data = bundle()
        real = nineslice.nineslice_measure(data)
        for key, code in (
                ("corners_identical", "nineslice-corners"),
                ("edges_ok", "nineslice-stretch"),
                ("centre_ok", "nineslice-stretch"),
                ("identity_ok", "nineslice-identity"),
                ("crush_refused", "nineslice-crush")):
            broken = dict(real, **{key: 0})
            with mock.patch.object(
                    nineslice, "nineslice_measure",
                    return_value=broken):
                rep = report_of(data)
            self.assertIn(code, rep["by_code"], key)

    def test_limits_block(self):
        def many_sizes(data):
            data["constraints"]["min_sizes"] = 99
        rep = report_of(bundle(many_sizes))
        self.assertIn("nineslice-limits", rep["by_code"])
        self.assertFalse(rep["ok"])

        def tight_scale(data):
            data["constraints"]["max_centre_scale_x100"] = 200
        rep = report_of(bundle(tight_scale))
        self.assertIn("nineslice-limits", rep["by_code"])

    def test_deterministic_block(self):
        data = bundle()
        real = nineslice.nineslice_sheet_bytes(data)
        calls = {"n": 0}

        def flaky(_bundle):
            calls["n"] += 1
            return real if calls["n"] % 2 else real + b"x"
        with mock.patch.object(
                nineslice, "nineslice_sheet_bytes",
                side_effect=flaky):
            rep = report_of(data)
        self.assertIn("nineslice-deterministic",
                      rep["by_code"])

    def test_licence_local_block(self):
        def bundled(data):
            data["nineslice_licence"]["assets_bundled"] = True
        rep = report_of(bundle(bundled))
        self.assertIn("nineslice-licence", rep["by_code"])

        def wrong_code(data):
            data["nineslice_licence"]["code"] = "GPL"
        rep = report_of(bundle(wrong_code))
        self.assertIn("nineslice-licence", rep["by_code"])

        def account(data):
            data["account"] = "someone"
            data["remote_asset"] = "https://example.invalid"
        rep = report_of(bundle(account))
        self.assertIn("nineslice-local", rep["by_code"])

    def test_outputs_and_rendered_block(self):
        data = bundle()
        data["outputs"]["sheet"]["hash"] = "0" * 64
        rep = report_of(data)
        self.assertIn("nineslice-ship", rep["by_code"])

        data = bundle()
        data["rendered"]["sizes"] = 99
        rep = report_of(data)
        self.assertIn("nineslice-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["nineslice_verified"])

    def test_accepted_waiver(self):
        data = bundle(loose_scale)
        data["accepted"] = [{
            "code": "nineslice-loose-scale",
            "reason": "loose centre ceiling accepted"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [{
            "code": "nineslice-loose-scale"}]
        rep = report_of(data)
        self.assertIn("nineslice-accept-no-reason",
                      rep["by_code"])
        data["accepted"] = [{
            "code": "nineslice-nope", "reason": "x"}]
        rep = report_of(data)
        self.assertIn("nineslice-accept-unknown-code",
                      rep["by_code"])

    def test_coverage_eleven(self):
        cov = nineslice.nineslice_coverage()
        self.assertEqual(cov["total"], 11)
        self.assertEqual(cov["enforced"], 11)
        self.assertEqual(cov["guarantees"], [
            "plan", "corners", "stretch", "identity",
            "crush", "measure", "limits",
            "deterministic", "licence", "local", "ship"])

    def test_text_and_check(self):
        plan = nineslice.nineslice_gate_plan(bundle())
        check = nineslice.nineslice_check(plan)
        self.assertTrue(check["ok"])
        text = nineslice.nineslice_text(plan)
        self.assertIn("nineslice_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            nineslice.nineslice_check({})
        self.assertEqual(str(ctx.exception),
                         "not a nineslice_gate_plan dict")

    def test_handler_measure_and_declared(self):
        handler = nineslice.HANDLERS["film.nineslice"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["nineslice_ready"])
        self.assertEqual(
            measured["rendered"]["compile_hash"],
            COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        unwrapped = handler({"bundle": bundle()})
        self.assertEqual(unwrapped["mode"], "declared")
        self.assertTrue(unwrapped["nineslice_ready"])

    def test_handler_rejects(self):
        handler = nineslice.HANDLERS["film.nineslice"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class NinesliceRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.nineslice", nineslice.HANDLERS)
        self.assertIn("film.nineslice", nineslice.INFO)
        self.assertEqual(nineslice.CAPABILITY,
                         "film.nineslice")
        from white_rose import core
        self.assertEqual(len(core.HANDLERS), 446)
        self.assertIn("film.nineslice", core.HANDLERS)

    def test_factory_binding(self):
        self.assertEqual(nineslice.nineslice_check.__name__,
                         "nineslice_check")
        self.assertEqual(nineslice.nineslice_check.__module__,
                         "white_rose.nineslice")
        self.assertIn("nineslice_gate_plan",
                      nineslice.nineslice_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/nineslice_demo.json",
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
            report_sha(demo["nineslice_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["nineslice_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["nineslice_failure"]), BAD_SHA)


if __name__ == "__main__":
    unittest.main()
