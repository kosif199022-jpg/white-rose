"""اختبارات بوابة film.meshdirector (دلتا V4).

مقطع إثبات القلم الحي نفسه (meshdirector-roar-demo:
92 إطارًا و48fps وقفل منحنى 0cddf348 وقفل مطر
9ef000ec)؛ حقائق الإثبات معاد إنتاجها بالهاش:
التجميع والتقرير الجيد وLUT .cube كلها مطابقة
لتشغيل وحدة القلم. السيئة قفل منحنى مبدّل.
الوحدة نفسها على ريموت الوردة بايت-مطابق منذ
كوميتات meshdirector المتزامنة؛ هذا الاختبار
والديمو موسّعان بنمط الشرائح.
"""
import copy
import hashlib
import json
import math
import unittest

from white_rose import meshdirector

GOOD_SHA = "ef0e55b0931277c7556af0496b0dc6b8331fb567b7dd257e481eeb1a67b1adb9"
BAD_SHA = "cb04bccc414a6eb3c0e1b93b132619cc34e9f29f9e7bbd7c9e4014da82f00338"
COMPILE_SHA = "389890e587b4a239b8196399d817358c6bb8dc8bbbbf9994d8e6d83e5e6978b4"
CURVE_LOCK = "0cddf348cf091ce83e53725bab62655029880628d02413eff4de09022e321b6e"
RAIN_LOCK = "9ef000ec1fb110d5e03bc4f877c59874afb05b0d9f801740b7f8a76f4777881b"
CUBE_SHA = "0705e2abebb765c89870ba1e43005e0a71b509ab4bf23c6b1aa852695fc566ce"


def bundle(mutate=None):
    data = copy.deepcopy(
        meshdirector.meshdirector_demo_bundle())
    if mutate is not None:
        mutate(data)
    return data


def report_of(data):
    return meshdirector.meshdirector_report(
        meshdirector.meshdirector_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class MeshdirectorCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = meshdirector.meshdirector_compile(
            "meshdirector-roar-demo")
        digest = hashlib.sha256(json.dumps(
            out, sort_keys=True,
            separators=(",", ":")).encode()).hexdigest()
        self.assertEqual(digest, COMPILE_SHA)
        self.assertEqual(out["curve_lock"], CURVE_LOCK)
        self.assertEqual(out["rain_lock"], RAIN_LOCK)
        self.assertEqual(out["frames"], 92)
        self.assertEqual(out["fps"], 48)

    def test_curve_and_jaw(self):
        curve = meshdirector.meshdirector_neck_curve(92)
        self.assertEqual(len(curve), 92)
        self.assertEqual(
            meshdirector.meshdirector_curve_lock(curve),
            CURVE_LOCK)
        peak = max(meshdirector.meshdirector_jaw_open(j / 91)
                   for j in range(92))
        self.assertAlmostEqual(peak, 0.999972103560416)

    def test_fabrik_reaches_and_preserves(self):
        pts = [(0, 0), (30, 10), (55, 5), (80, 20)]
        chain, _ = meshdirector.meshdirector_fabrik(
            pts, (70, 45))
        self.assertLess(math.dist(chain[-1], (70, 45)), 1e-4)
        for i in range(len(pts) - 1):
            self.assertAlmostEqual(
                math.dist(chain[i], chain[i + 1]),
                math.dist(pts[i], pts[i + 1]), places=6)

    def test_slip_budgets(self):
        self.assertTrue(
            meshdirector.meshdirector_ground_slip(
                [(0, 0), (1, 1)], [(0, 0), (1, 1)])["ok"])
        self.assertFalse(
            meshdirector.meshdirector_ground_slip(
                [(0, 0)], [(10, 0)])["ok"])
        self.assertTrue(
            meshdirector.meshdirector_contact_slip(
                [(0, 0)], [(5, 5)], (5, 5))["ok"])

    def test_twoview_clearance_flash(self):
        self.assertTrue(meshdirector.meshdirector_two_view(
            [0, 10, 20], [1, 11, 19])["ok"])
        self.assertFalse(meshdirector.meshdirector_two_view(
            [0], [30])["ok"])
        clear = meshdirector.meshdirector_clearance(
            [4, 17, 9], 0.0)
        self.assertEqual(clear["min_gap"], 4)
        self.assertEqual(clear["worst_frame"], 0)
        self.assertTrue(meshdirector.meshdirector_flash_rate(
            [0.4, 0.45, 0.5, 0.48], 48)["ok"])

    def test_rain_deterministic(self):
        a = meshdirector.meshdirector_rain_field(4, 64, 7)
        b = meshdirector.meshdirector_rain_field(4, 64, 7)
        self.assertEqual(a, b)
        self.assertEqual(
            meshdirector.meshdirector_curve_lock(a),
            RAIN_LOCK)
        crown = meshdirector.meshdirector_splash_crown(0, 0)
        self.assertEqual(len(crown), 14)
        self.assertAlmostEqual(
            meshdirector.meshdirector_terminal_velocity(2.0),
            6.547699617304318)

    def test_lut_proof(self):
        text = meshdirector.meshdirector_cube_text()
        self.assertEqual(
            hashlib.sha256(text.encode()).hexdigest(),
            CUBE_SHA)
        result = meshdirector.meshdirector_validate_cube(text)
        self.assertTrue(result["ok"])
        self.assertEqual(result["entries"], 4913)

    def test_parity_and_tools(self):
        curve = meshdirector.meshdirector_neck_curve(10)
        self.assertTrue(meshdirector.meshdirector_parity(
            curve, curve)["ok"])
        tools = meshdirector.meshdirector_select_tools(
            ["curve", "rain", "grade", "fabrik"])
        covered = set()
        for tool in tools:
            covered.update(tool["covers"])
        self.assertEqual(
            covered, {"curve", "rain", "grade", "fabrik"})


class MeshdirectorGateTests(unittest.TestCase):
    def test_good_bad_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["ok"])
        self.assertEqual(good["errors"], 0)

        def tamper(data):
            data["curve_lock"] = "0" * 64
        bad = report_of(bundle(tamper))
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertFalse(bad["ok"])

    def test_rain_tamper_blocks(self):
        def tamper(data):
            data["rain_lock"] = "0" * 64
        rep = report_of(bundle(tamper))
        self.assertFalse(rep["ok"])
        self.assertIn("rain",
                      [f["code"] for f in rep["findings"]])

    def test_slip_twoview_clearance_block(self):
        def slip(data):
            data["actor"] = [(0, 0)]
            data["plate"] = [(10, 0)]
        self.assertFalse(report_of(bundle(slip))["ok"])

        def view(data):
            data["front_deg"] = [0]
            data["side_deg"] = [30]
        self.assertFalse(report_of(bundle(view))["ok"])

        def gaps(data):
            data["gaps"] = [-1, 5]
        self.assertFalse(report_of(bundle(gaps))["ok"])

    def test_flash_lut_parity_tools_block(self):
        def flash(data):
            data["luma"] = [0.0, 0.5] * 12
            data["fps"] = 48
        self.assertFalse(report_of(bundle(flash))["ok"])

        def lut(data):
            data["cube_text"] = "LUT_3D_SIZE 2\n0 0 0\n"
        self.assertFalse(report_of(bundle(lut))["ok"])

        def tools(data):
            data["task_tags"] = ["nonexistent-tag"]
        self.assertFalse(report_of(bundle(tools))["ok"])

    def test_coverage_eleven(self):
        cov = meshdirector.meshdirector_coverage()
        self.assertEqual(cov["guarantees"], 11)
        self.assertEqual(
            [g[0] for g in
             meshdirector.MESHDIRECTOR_GUARANTEES],
            ["curve", "fabrik", "slip", "twoview",
             "clearance", "flash", "rain", "lut",
             "parity", "tools", "ship"])

    def test_text_and_check(self):
        plan = meshdirector.meshdirector_plan(bundle())
        check = meshdirector.meshdirector_check(plan)
        self.assertTrue(check["ok"])
        text = meshdirector.meshdirector_text(plan)
        self.assertIn("meshdirector-roar-demo", text)
        self.assertIn("lock=0cddf348cf09", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError):
            meshdirector.meshdirector_check({})

    def test_handler_demo_and_bundle(self):
        handler = meshdirector.HANDLERS["film.meshdirector"]
        self.assertTrue(handler({})["ok"])
        self.assertTrue(handler({"bundle": bundle()})["ok"])
        bad = bundle()
        bad["curve_lock"] = "0" * 64
        self.assertFalse(handler({"bundle": bad})["ok"])


class MeshdirectorRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.meshdirector",
                      meshdirector.HANDLERS)
        self.assertIn("film.meshdirector", meshdirector.INFO)

    def test_demo_file_hash(self):
        with open("examples/meshdirector_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 367)
        body = {k: v for k, v in demo.items()
                if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(
            demo["sample_application"]["curve_lock"],
            CURVE_LOCK)
        self.assertEqual(
            report_sha(demo["meshdirector_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["meshdirector_failure"]),
            BAD_SHA)


if __name__ == "__main__":
    unittest.main()
