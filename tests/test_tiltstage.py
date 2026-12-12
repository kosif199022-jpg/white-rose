"""اختبارات بوابة film.tiltstage (أصول 2.5D ككود).

مقطع إثبات القلم الحي نفسه (tiltstage-harbour-demo:
9 أصول و19 إطارًا و7 أنواع وورقة 480x512 وصفر
تداخل)؛ حقائق الإثبات معاد إنتاجها بالهاش:
التجميع والبيان وتصدير JSON بصيغة حزمة القلم
وCSV وورقة PNG كلها مطابقة لملفات القلم
المنشورة. السيئة رخصة MIT ومصيّر سحابي،
والتحذيرية خاصة بالوردة (ميل متطرف 55 درجة؛
القلم لا تحذير عنده) وموثّقتان. blob fce1ee31.
"""
import copy
import hashlib
import json
import unittest

from white_rose import tiltstage

GOOD_SHA = "df61eb7920d551b46ebf3cd0999aaeeb90d6146ea7383197a2cf828d5d7748a4"
BAD_SHA = "7357e713e010f2e191d141d45737070297ad4293662514fe8e1d36066a45dda1"
WARN_SHA = "4462275d785cd98d343a3b9b7f86ef696f1e4c93f8e54a554f13e86a55fbcaa7"
COMPILE_SHA = "4d2a1dca579f1a9d24c1744c6d54966386985089aa2dc96a7e403ac8eb2adc0c"
MANIFEST_SHA = "56181af7"
EXPORT_JSON_SHA = "bbf6afd9"
EXPORT_CSV_SHA = "d774875e"
PNG_SHA = "b1d965a7a5a92dc2246c5d6be73bdf2246a05700babc81f31215e3c6906ab16b"


def bundle(mutate=None):
    data = copy.deepcopy(tiltstage.tiltstage_demo_bundle())
    if mutate is not None:
        mutate(data)
    try:
        m = tiltstage.tiltstage_measure(data)
        data["measures"] = {k: m[k] for k in (
            "assets", "frames", "kinds", "sheet_w",
            "sheet_h", "overlaps", "walls",
            "min_contrast")}
        data["outputs"] = tiltstage.tiltstage_outputs(data)
    except (ValueError, TypeError, KeyError):
        pass
    compiled = tiltstage._tiltstage_compile_bundle(data)
    data["compile_hash"] = compiled["compile_hash"]
    data["rendered"] = compiled
    data["status"] = "completed"
    data["accepted"] = []
    return data


def extreme_tilt(data):
    data["camera"]["tilt_deg"] = 55


def report_of(data):
    return tiltstage.tiltstage_report(
        tiltstage.tiltstage_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class TiltstageCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = bundle()["rendered"]
        self.assertEqual(out["compile_hash"], COMPILE_SHA)
        self.assertEqual(out["assets"], 9)
        self.assertEqual(out["frames"], 19)
        self.assertEqual(out["kinds"], 7)
        self.assertEqual(out["sheet"], [480, 512])
        self.assertEqual(out["overlaps"], 0)

    def test_units_projection(self):
        data = bundle()
        hero = data["assets"][0]
        sx, sy = tiltstage.tiltstage_project(data, hero)
        self.assertEqual(sx, 96.0)
        self.assertEqual(sy, 117.9579)
        self.assertLess(sy, 3 * 48)
        raised = dict(hero, z=1)
        self.assertLess(
            tiltstage.tiltstage_project(data, raised)[1], sy)
        scarf = data["assets"][1]
        self.assertEqual(
            tiltstage.tiltstage_project(data, scarf),
            [96.0, 60.3579])

    def test_units_atlas_contrast_determinism(self):
        data = bundle()
        atlas = tiltstage.tiltstage_atlas(data)
        self.assertEqual(len(atlas["rects"]), 19)
        self.assertEqual(atlas["rows"], 4)
        self.assertEqual(atlas["overlaps"], 0)
        for rect in atlas["rects"]:
            self.assertLessEqual(rect["x"] + rect["w"],
                                 atlas["sheet_w"])
            self.assertLessEqual(rect["y"] + rect["h"],
                                 atlas["sheet_h"])
        contrast = tiltstage.tiltstage_contrast(data)
        self.assertEqual(min(contrast.values()), 0.2851)
        self.assertEqual(contrast["lamp"], 0.2851)
        m = tiltstage.tiltstage_measure(data)
        self.assertEqual(m["walls"], 2)
        self.assertEqual(m["min_contrast"], 0.2851)
        det = tiltstage.tiltstage_determinism(data)
        self.assertTrue(det["identical"])
        self.assertEqual(det["first_hash"],
                         data["outputs"]["sheet"]["hash"])

    def test_exports_proof(self):
        data = bundle()
        pen = {k: v for k, v in data.items()
               if k not in ("board", "licence", "rendered",
                            "status", "accepted")}
        pen["licence"] = pen.pop("stage_licence")
        pairs = (
            (tiltstage.tiltstage_manifest_text(data),
             MANIFEST_SHA),
            (tiltstage.tiltstage_export_json_text(pen),
             EXPORT_JSON_SHA),
            (tiltstage.tiltstage_export_csv_text(data),
             EXPORT_CSV_SHA))
        for text, want in pairs:
            digest = hashlib.sha256(
                text.encode()).hexdigest()
            self.assertTrue(digest.startswith(want), want)
        self.assertIn("hero,character,0,0,0,96,128",
                      tiltstage.tiltstage_export_csv_text(data))
        self.assertIn("assets 9 frames 19 kinds 7",
                      tiltstage.tiltstage_manifest_text(data))
        self.assertEqual(data["outputs"]["sheet"]["file"],
                         "tiltstage/harbour_sheet.png")
        self.assertEqual(data["outputs"]["atlas"]["file"],
                         "tiltstage/harbour_atlas.csv")

    def test_png_sheet(self):
        data = bundle()
        png = tiltstage.tiltstage_png_bytes(data)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)
        self.assertEqual(
            png, tiltstage.tiltstage_png_bytes(
                copy.deepcopy(data)))

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            tiltstage.tiltstage_compile("", {})
        with self.assertRaises(ValueError):
            tiltstage.tiltstage_plan("nope")
        with self.assertRaises(ValueError):
            tiltstage.tiltstage_atlas({"assets": []})

    def test_deepcopy_isolation(self):
        data = bundle()
        snapshot = copy.deepcopy(data["outputs"])
        tiltstage._tiltstage_compile_bundle(data)
        self.assertEqual(data["outputs"], snapshot)


class TiltstageGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["tiltstage_ready"])

        def cloud(data):
            data["renderer"] = "cloud-tiltstage"
        bad = bundle(cloud)
        bad["licence"] = "MIT"
        bad = report_of(bad)
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        warn = report_of(bundle(extreme_tilt))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("tiltstage-extreme-tilt",
                      warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_camera_profile_block(self):
        def own_camera(data):
            data["assets"][0]["camera"] = {"tilt_deg": 10}
        rep = report_of(bundle(own_camera))
        self.assertIn("tiltstage-camera", rep["by_code"])
        self.assertFalse(rep["ok"])

        def wall(data):
            data["assets"][2]["wall"] = "centre"
        rep = report_of(bundle(wall))
        self.assertIn("tiltstage-profile", rep["by_code"])

        def height(data):
            data["assets"][0]["h_cells"] = 2.4
        rep = report_of(bundle(height))
        self.assertIn("tiltstage-profile", rep["by_code"])

    def test_atlas_quality_block(self):
        def pivot(data):
            data["assets"][0]["pivot"] = [1.5, 0.5]
        rep = report_of(bundle(pivot))
        self.assertIn("tiltstage-atlas", rep["by_code"])

        def pale(data):
            for asset in data["assets"]:
                asset["colour"] = [238, 230, 214]
        rep = report_of(bundle(pale))
        self.assertIn("tiltstage-quality", rep["by_code"])
        self.assertFalse(rep["ok"])

        def measures(data):
            pass
        data = bundle(measures)
        data["measures"]["frames"] = 18
        rep = report_of(data)
        self.assertIn("tiltstage-atlas", rep["by_code"])

    def test_folders_licence_local_block(self):
        def versioned(data):
            data["folders"]["assets"]["versioned"] = True
            data["folders"]["sheets"]["exports"] = ["hero"]
        rep = report_of(bundle(versioned))
        self.assertIn("tiltstage-folders", rep["by_code"])
        self.assertGreaterEqual(rep["errors"], 2)

        def bundled(data):
            data["stage_licence"]["assets_bundled"] = True
        rep = report_of(bundle(bundled))
        self.assertIn("tiltstage-licence", rep["by_code"])

        def account(data):
            data["account"] = "someone"
            data["remote_asset"] = "https://example.invalid"
        rep = report_of(bundle(account))
        self.assertIn("tiltstage-local", rep["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"]["frames"] = 99
        rep = report_of(data)
        self.assertIn("tiltstage-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["tiltstage_verified"])

    def test_accepted_waiver(self):
        data = bundle(extreme_tilt)
        data["accepted"] = [{
            "code": "tiltstage-extreme-tilt",
            "reason": "extreme stage accepted"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [{
            "code": "tiltstage-extreme-tilt"}]
        rep = report_of(data)
        self.assertIn("tiltstage-accept-no-reason",
                      rep["by_code"])

    def test_coverage_nine(self):
        cov = tiltstage.tiltstage_coverage()
        self.assertEqual(cov["total"], 9)
        self.assertEqual(cov["enforced"], 9)
        self.assertEqual(cov["guarantees"], [
            "camera", "profile", "atlas", "deterministic",
            "quality", "folders", "licence", "local",
            "ship"])

    def test_text_and_check(self):
        plan = tiltstage.tiltstage_plan(bundle())
        check = tiltstage.tiltstage_check(plan)
        self.assertTrue(check["ok"])
        text = tiltstage.tiltstage_text(plan)
        self.assertIn("tiltstage_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            tiltstage.tiltstage_check({})
        self.assertEqual(str(ctx.exception),
                         "not a tiltstage_plan dict")

    def test_handler_measure_and_declared(self):
        handler = tiltstage.HANDLERS["film.tiltstage"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["tiltstage_ready"])
        self.assertEqual(
            measured["rendered"]["compile_hash"],
            COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        unwrapped = handler({"bundle": bundle()})
        self.assertEqual(unwrapped["mode"], "declared")
        self.assertTrue(unwrapped["tiltstage_ready"])

    def test_handler_rejects(self):
        handler = tiltstage.HANDLERS["film.tiltstage"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class TiltstageRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.tiltstage", tiltstage.HANDLERS)
        self.assertIn("film.tiltstage", tiltstage.INFO)
        self.assertEqual(tiltstage.CAPABILITY,
                         "film.tiltstage")

    def test_factory_binding(self):
        self.assertEqual(tiltstage.tiltstage_check.__name__,
                         "tiltstage_check")
        self.assertEqual(tiltstage.tiltstage_check.__module__,
                         "white_rose.tiltstage")
        self.assertIn("tiltstage_plan",
                      tiltstage.tiltstage_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/tiltstage_demo.json",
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
            report_sha(demo["tiltstage_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["tiltstage_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["tiltstage_failure"]), BAD_SHA)


if __name__ == "__main__":
    unittest.main()
