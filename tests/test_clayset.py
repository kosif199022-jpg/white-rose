"""اختبارات بوابة film.clayset (صلصال إيقاف-حركة).

مقطع إثبات القلم الحي نفسه (clayset-harbour-demo:
10 قطع و6 وضعيات وتغطية ~0.233 وزحف 0.0038)؛
حقائق الإثبات معاد إنتاجها بالهاش: التجميع
والبيان وتصدير JSON بصيغة حزمة القلم وCSV وورقة
PNG كلها مطابقة لملفات القلم المنشورة. السيئة
رخصة MIT ومصيّر سحابي، والتحذيرية خاصة بالوردة
(حبيبات ثقيلة؛ القلم لا تحذير عنده) وموثّقتان.
blob cc103306، sha256 ‏4b0a6504.
"""
import copy
import hashlib
import json
import unittest

from white_rose import clayset

GOOD_SHA = "385c7a33462e09c482e98eb600099d534d49dfd3a1811f48ef2d4bbfc0ceab7d"
BAD_SHA = "ddd53841feff8bf59d2d768075f9cba40498f9e5534fb697ffb558100ccb70e7"
WARN_SHA = "f74e7c3340b2fd75d645087d0d02b566617ca9e7ea338a294eeb38348f20d8f4"
COMPILE_SHA = "578306872fcf7e25c7ade1e8c88b6b76b1289be7ce8e8a1c560ab8a712760c4c"
MANIFEST_SHA = "5735b218"
EXPORT_JSON_SHA = "4c091ada"
EXPORT_CSV_SHA = "5b14ba14"
PNG_SHA = "ab11439a8ba8d11c0690347da85b31dd0383ec438ca52ce103a4028845e27dee"


def bundle(mutate=None):
    data = copy.deepcopy(clayset.clayset_demo_bundle())
    if mutate is not None:
        mutate(data)
    compiled = clayset._clayset_compile_bundle(data)
    data["compile_hash"] = compiled["compile_hash"]
    data["rendered"] = compiled
    data["status"] = "completed"
    data["accepted"] = []
    return data


def heavy_grain(data):
    data["set"]["grain"] = 0.12


def report_of(data):
    return clayset.clayset_report(
        clayset.clayset_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class ClaysetCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = bundle()["rendered"]
        self.assertEqual(out["compile_hash"], COMPILE_SHA)
        self.assertEqual(out["pieces"], 10)
        self.assertEqual(out["poses"], 6)
        self.assertEqual(out["coverage"],
                         [0.23323, 0.233746, 0.231166,
                          0.231166, 0.235294, 0.236842])
        self.assertEqual(out["crawl"]["mean"], 0.003797)
        self.assertEqual(out["crawl"]["max"], 0.008768)

    def test_units(self):
        data = bundle()
        self.assertLess(clayset.clayset_smin(0.1, 0.1, 0.12),
                        0.1)
        self.assertEqual(clayset.clayset_smin(0.1, 0.3, 0),
                         0.1)
        self.assertEqual(clayset.clayset_dent_depth(data),
                         [0.05, 0.04, 0.035])
        self.assertEqual(
            [clayset.clayset_pose_at(data, t)["pose"]
             for t in (0, 0.09, 0.25, 0.51)], [0, 1, 3, 0])
        crawl = clayset.clayset_crawl(data)
        self.assertTrue(0 < crawl["mean"] <= 0.05)
        self.assertEqual(crawl["probes"], 5)
        for measure in data["measures"]:
            self.assertEqual(measure["lowest_y"], 0.0)
            self.assertEqual(measure["foot_lowest_y"], 0.0)
            self.assertTrue(0.2 < measure["coverage"] < 0.25)
        inside = clayset.clayset_sdf(
            data, data["poses"][0], (0, 0.85, 0))
        outside = clayset.clayset_sdf(
            data, data["poses"][0], (1.9, 2.9, 0))
        self.assertLess(inside, 0)
        self.assertGreater(outside, 0)

    def test_exports_proof(self):
        data = bundle()
        pen = {k: v for k, v in data.items()
               if k not in ("board", "licence", "rendered",
                            "status", "accepted",
                            "host_licence")}
        pen["licence"] = data["host_licence"]
        pairs = (
            (clayset.clayset_manifest_text(data),
             MANIFEST_SHA),
            (clayset.clayset_export_json_text(pen),
             EXPORT_JSON_SHA),
            (clayset.clayset_export_csv_text(data),
             EXPORT_CSV_SHA))
        for text, want in pairs:
            digest = hashlib.sha256(
                text.encode()).hexdigest()
            self.assertTrue(digest.startswith(want), want)
        self.assertIn("pose,name,coverage",
                      clayset.clayset_export_csv_text(data))
        self.assertIn("poses 6",
                      clayset.clayset_manifest_text(data))
        self.assertEqual(data["outputs"]["scene"]["file"],
                         "clay/harbour-wave.clay.json")

    def test_png_sheet(self):
        data = bundle()
        png = clayset.clayset_png_bytes(data)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            clayset.clayset_compile("", {})
        with self.assertRaises(ValueError):
            clayset.clayset_plan("nope")

    def test_deepcopy_isolation(self):
        data = bundle()
        snapshot = copy.deepcopy(data["outputs"])
        clayset._clayset_compile_bundle(data)
        self.assertEqual(data["outputs"], snapshot)


class ClaysetGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["clayset_ready"])

        def cloud(data):
            data["renderer"] = "cloud-clayset"
        bad = bundle(cloud)
        bad["licence"] = "MIT"
        bad = report_of(bad)
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        warn = report_of(bundle(heavy_grain))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("clayset-heavy-grain", warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_sculpt_material_block(self):
        def dissolve(data):
            data["sculpt"]["join_k"] = 0.9
            data["sculpt"]["dents"] = \
                data["sculpt"]["dents"][:1]
        rep = report_of(bundle(dissolve))
        self.assertIn("clayset-sculpt", rep["by_code"])

        def plastic(data):
            data["pieces"][0]["material"] = {
                "roughness": 0.2, "shine": 0.9}
        rep = report_of(bundle(plastic))
        self.assertIn("clayset-material", rep["by_code"])
        self.assertFalse(rep["ok"])

    def test_time_set_block(self):
        def fast(data):
            data["timing"]["poses_per_second"] = 24
            data["timing"]["interpolate"] = True
        rep = report_of(bundle(fast))
        self.assertIn("clayset-time", rep["by_code"])
        self.assertGreaterEqual(rep["errors"], 2)

        def stage(data):
            data["set"]["backdrop"] = "canvas"
            data["set"]["key_kelvin"] = 6000
        rep = report_of(bundle(stage))
        self.assertIn("clayset-set", rep["by_code"])

    def test_contact_host_block(self):
        def floating(data):
            for pose in data["poses"]:
                pose.setdefault("offsets", {})["foot_l"] = \
                    [0, 0.5, 0]
                pose["offsets"]["foot_r"] = [0, 0.5, 0]
                pose["offsets"]["body"] = [0, 0.5, 0]
        rep = report_of(bundle(floating))
        self.assertIn("clayset-contact", rep["by_code"])

        def assets(data):
            data["host_licence"]["assets_bundled"] = True
            data["remote_asset"] = \
                "https://example.invalid/x.glb"
        rep = report_of(bundle(assets))
        self.assertIn("clayset-host-licence", rep["by_code"])
        self.assertIn("clayset-local", rep["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"]["poses"] = 99
        rep = report_of(data)
        self.assertIn("clayset-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["clayset_verified"])

    def test_accepted_waiver(self):
        data = bundle(heavy_grain)
        data["accepted"] = [{
            "code": "clayset-heavy-grain",
            "reason": "heavy-grained bundle accepted"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [{
            "code": "clayset-heavy-grain"}]
        rep = report_of(data)
        self.assertIn("clayset-accept-no-reason",
                      rep["by_code"])

    def test_coverage_eight(self):
        cov = clayset.clayset_coverage()
        self.assertEqual(cov["total"], 8)
        self.assertEqual(cov["enforced"], 8)
        self.assertEqual(cov["guarantees"], [
            "sculpt", "material", "time", "set", "contact",
            "licence", "local", "ship"])

    def test_text_and_check(self):
        plan = clayset.clayset_plan(bundle())
        check = clayset.clayset_check(plan)
        self.assertTrue(check["ok"])
        text = clayset.clayset_text(plan)
        self.assertIn("clayset_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            clayset.clayset_check({})
        self.assertEqual(str(ctx.exception),
                         "not a clayset_plan dict")

    def test_handler_measure_and_declared(self):
        handler = clayset.HANDLERS["film.clayset"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["clayset_ready"])
        self.assertEqual(
            measured["rendered"]["compile_hash"],
            COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        unwrapped = handler({"bundle": bundle()})
        self.assertEqual(unwrapped["mode"], "declared")
        self.assertTrue(unwrapped["clayset_ready"])

    def test_handler_rejects(self):
        handler = clayset.HANDLERS["film.clayset"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class ClaysetRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.clayset", clayset.HANDLERS)
        self.assertIn("film.clayset", clayset.INFO)

    def test_factory_binding(self):
        self.assertEqual(clayset.clayset_check.__name__,
                         "clayset_check")
        self.assertEqual(clayset.clayset_check.__module__,
                         "white_rose.clayset")
        self.assertIn("clayset_plan",
                      clayset.clayset_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/clayset_demo.json",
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
            report_sha(demo["clayset_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["clayset_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["clayset_failure"]), BAD_SHA)


if __name__ == "__main__":
    unittest.main()
