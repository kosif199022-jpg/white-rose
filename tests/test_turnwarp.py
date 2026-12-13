"""اختبارات بوابة film.turnwarp (مقبض دوران وتشويه
شبكي 2.5D).

مقطع إثبات القلم الحي نفسه
(turnwarp-head-demo: رسم 20x18 و5 وضعيات و188 خلية
معتمة وهوية سليمة ورتابة مركز ثقل وعرض 10-15
وورقة 624x108)؛ حقائق الإثبات معاد إنتاجها بالهاش:
التجميع والبيان وتصدير CSV والمواصفة وورقة PNG
وعمق PNG كلها مطابقة لملفات القلم المنشورة، وتصدير
JSON بصيغة حزمة القلم مثبّت ببصمته. السيئة رخصة
Apache-2.0 ومصيّر سحابي، والتحذيرية خاصة بالوردة
(سقف إزاحة رخو فوق مرتين ونصف المقاس؛ القلم لا
تحذير عنده) وموثّقتان.
"""
import copy
import hashlib
import json
import unittest
from unittest import mock

from white_rose import turnwarp

GOOD_SHA = "9a9e7566433110ab160a6922c2e925ed46f51c077a51a65924ce0cc9bd69335c"
BAD_SHA = "513efa1e1fd17cb15ec56237f1733cada670846bf0adcc456c03caaf72907a22"
WARN_SHA = "130783d319691126b841c7fdb8c5cf8abf0cb5282b8040dbe4300c2cbc305770"
COMPILE_SHA = "23f2d9ab8e57a4318f761c4910633e19076eb413bd017e7cd8c5400fca6cc018"
MANIFEST_SHA = "451197cf"
EXPORT_JSON_SHA = "8340e7e0"
EXPORT_CSV_SHA = "ac578ed0"
SPEC_SHA = "cd0eaec0"
SHEET_PNG_SHA = "8812f30461e4a9b0f9002b835d74dd66aeffa581dec0d6d52919dd56ab02f98f"
DEPTH_PNG_SHA = "8ab8b9947a65137730dbe42ddb13411af72bf1f56892999915092795e7c7040a"


def bundle(mutate=None):
    data = copy.deepcopy(turnwarp.turnwarp_demo_bundle())
    if mutate is not None:
        mutate(data)
    try:
        data["measures"] = turnwarp.turnwarp_measure(data)
        data["outputs"] = turnwarp.turnwarp_outputs(data)
    except (ValueError, TypeError, KeyError):
        pass
    compiled = turnwarp._turnwarp_compile_bundle(data)
    data["compile_hash"] = compiled["compile_hash"]
    data["rendered"] = compiled
    data["status"] = "completed"
    data["accepted"] = []
    return data


def loose_displacement(data):
    data["constraints"]["max_displacement_x100"] = 900


def report_of(data):
    return turnwarp.turnwarp_report(
        turnwarp.turnwarp_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class TurnwarpCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = bundle()["rendered"]
        self.assertEqual(out["compile_hash"], COMPILE_SHA)
        self.assertEqual(out["poses"], 5)
        self.assertEqual(out["opaque_src"], 188)
        self.assertEqual(out["identity_ok"], 1)

    def test_measure_proof(self):
        m = turnwarp.turnwarp_measure(bundle())
        self.assertEqual((m["w"], m["h"]), (20, 18))
        self.assertEqual(m["poses"], 5)
        self.assertEqual(m["opaque_src"], 188)
        self.assertEqual(m["opaque_min"], 127)
        self.assertEqual(m["opaque_max"], 188)
        self.assertEqual(m["opaque_ratio_pct"], 68)
        self.assertEqual((m["width_min"], m["width_max"]),
                         (10, 15))
        self.assertEqual(m["identity_ok"], 1)
        self.assertEqual(m["identity_diff"], 0)
        self.assertEqual(m["monotonic_ok"], 1)
        self.assertEqual(m["lattice_effect_cells"], 28)
        self.assertEqual(m["displacement_max_x100"], 277)
        self.assertEqual(m["centroid_shift_max_x100"], 98)
        self.assertEqual((m["img_w"], m["img_h"]),
                         (624, 108))

    def test_identity_and_parallax(self):
        data = bundle()
        front = turnwarp.turnwarp_pose_pixels(data, "front")
        self.assertEqual(len(front), 108)
        nose = turnwarp.turnwarp_point(
            data, 9, 10, 9,
            {"turn": 0.8, "tilt": 0, "bend": 0})
        hair = turnwarp.turnwarp_point(
            data, 9, 10, 3,
            {"turn": 0.8, "tilt": 0, "bend": 0})
        self.assertGreater(nose[0], hair[0])
        still = turnwarp.turnwarp_point(
            data, 9, 10, 9,
            {"turn": 0, "tilt": 0, "bend": 0})
        self.assertEqual(still, (9.0, 10.0))

    def test_lattice_bend_moves_cells(self):
        data = bundle()
        bent = turnwarp.turnwarp_point(
            data, 19, 0, 3,
            {"turn": 0, "tilt": 0, "bend": 1})
        self.assertAlmostEqual(bent[0], 20.6)
        self.assertGreater(
            data["measures"]["lattice_effect_cells"], 0)
        unbent = turnwarp.turnwarp_point(
            data, 19, 0, 3,
            {"turn": 0, "tilt": 0, "bend": 0})
        self.assertEqual(unbent, (19.0, 0.0))

    def test_tilt_shears(self):
        data = bundle()
        tilted = turnwarp.turnwarp_point(
            data, 19, 9, 5,
            {"turn": 0, "tilt": 0.7, "bend": 0})
        still = turnwarp.turnwarp_point(
            data, 19, 9, 5,
            {"turn": 0, "tilt": 0, "bend": 0})
        self.assertGreater(tilted[1], still[1])

    def test_exports_proof(self):
        data = bundle()
        pen = copy.deepcopy(data)
        for key in ("board", "licence", "rendered",
                    "status", "accepted"):
            pen.pop(key)
        pen["licence"] = pen.pop("turnwarp_licence")
        pairs = (
            (turnwarp.turnwarp_manifest_text(data),
             MANIFEST_SHA),
            (turnwarp.turnwarp_export_json_text(pen),
             EXPORT_JSON_SHA),
            (turnwarp.turnwarp_export_csv_text(data),
             EXPORT_CSV_SHA),
            (turnwarp.turnwarp_spec_text(data), SPEC_SHA))
        for text, want in pairs:
            digest = hashlib.sha256(
                text.encode()).hexdigest()
            self.assertTrue(digest.startswith(want), want)
        self.assertIn("poses,5",
                      turnwarp.turnwarp_export_csv_text(data))
        self.assertIn("poses 5 opaque_src 188 identity_ok 1",
                      turnwarp.turnwarp_manifest_text(data))

    def test_png_proof(self):
        data = bundle()
        for blob, want, size in (
                (turnwarp.turnwarp_sheet_bytes(data),
                 SHEET_PNG_SHA, (624, 108)),
                (turnwarp.turnwarp_depth_bytes(data),
                 DEPTH_PNG_SHA, (120, 108))):
            self.assertTrue(blob.startswith(b"\x89PNG"))
            self.assertEqual(
                hashlib.sha256(blob).hexdigest(), want)
            from PIL import Image
            import io
            self.assertEqual(
                Image.open(io.BytesIO(blob)).size, size)
        self.assertEqual(
            turnwarp.turnwarp_sheet_bytes(data),
            turnwarp.turnwarp_sheet_bytes(copy.deepcopy(data)))
        self.assertEqual(
            turnwarp.turnwarp_depth_bytes(data),
            turnwarp.turnwarp_depth_bytes(copy.deepcopy(data)))

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            turnwarp.turnwarp_compile("", {})
        with self.assertRaises(ValueError):
            turnwarp.turnwarp_measure({})
        with self.assertRaises(ValueError):
            turnwarp.turnwarp_pose_pixels(bundle(), "nope")


class TurnwarpGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["turnwarp_ready"])

        def cloud(data):
            data["renderer"] = "cloud-turnwarp"
        bad = bundle(cloud)
        bad["licence"] = "Apache-2.0"
        bad = report_of(bad)
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        warn = report_of(bundle(loose_displacement))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("turnwarp-loose-displacement",
                      warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_measure_and_lattice_block(self):
        data = bundle()
        data["measures"]["opaque_src"] = 187
        rep = report_of(data)
        self.assertIn("turnwarp-measure", rep["by_code"])
        self.assertFalse(rep["ok"])

        def zero_lattice(data):
            data["lattice"]["offsets"] = [[0, 0]] * 12
        with self.assertRaises(ValueError):
            turnwarp.turnwarp_measure(bundle(zero_lattice))

        def short_depth(data):
            data["depth"] = data["depth"][:-1]
        with self.assertRaises(ValueError):
            turnwarp.turnwarp_measure(bundle(short_depth))

        def wild_turn(data):
            data["poses"][0]["turn"] = 2
        with self.assertRaises(ValueError):
            turnwarp.turnwarp_measure(bundle(wild_turn))

    def test_turn_tilt_identity_monotonic_block(self):
        data = bundle()
        real = turnwarp.turnwarp_measure(data)
        for broken, code in (
                (dict(real, width_min=real["width_max"]),
                 "turnwarp-turn"),
                (dict(real, identity_ok=0, identity_diff=3),
                 "turnwarp-identity"),
                (dict(real, monotonic_ok=0),
                 "turnwarp-monotonic"),
                (dict(real, lattice_effect_cells=0),
                 "turnwarp-lattice")):
            with mock.patch.object(
                    turnwarp, "turnwarp_measure",
                    return_value=broken):
                rep = report_of(data)
            self.assertIn(code, rep["by_code"], code)

        def no_tilt(data):
            for pose in data["poses"]:
                pose["tilt"] = 0
        rep = report_of(bundle(no_tilt))
        self.assertIn("turnwarp-tilt", rep["by_code"])
        self.assertFalse(rep["ok"])

    def test_limits_block(self):
        def tight_ratio(data):
            data["constraints"]["min_opaque_ratio_pct"] = 99
        rep = report_of(bundle(tight_ratio))
        self.assertIn("turnwarp-limits", rep["by_code"])
        self.assertFalse(rep["ok"])

        def many_poses(data):
            data["constraints"]["min_poses"] = 9
        rep = report_of(bundle(many_poses))
        self.assertIn("turnwarp-limits", rep["by_code"])

        def tight_cap(data):
            data["constraints"]["max_displacement_x100"] = 100
        rep = report_of(bundle(tight_cap))
        self.assertIn("turnwarp-limits", rep["by_code"])

    def test_deterministic_block(self):
        data = bundle()
        real = turnwarp.turnwarp_sheet_bytes(data)
        calls = {"n": 0}

        def flaky(_bundle):
            calls["n"] += 1
            return real if calls["n"] % 2 else real + b"x"
        with mock.patch.object(
                turnwarp, "turnwarp_sheet_bytes",
                side_effect=flaky):
            rep = report_of(data)
        self.assertIn("turnwarp-deterministic",
                      rep["by_code"])

    def test_licence_local_block(self):
        def bundled(data):
            data["turnwarp_licence"]["assets_bundled"] = True
        rep = report_of(bundle(bundled))
        self.assertIn("turnwarp-licence", rep["by_code"])

        def wrong_code(data):
            data["turnwarp_licence"]["code"] = "GPL-3.0"
        rep = report_of(bundle(wrong_code))
        self.assertIn("turnwarp-licence", rep["by_code"])

        def account(data):
            data["account"] = "someone"
            data["remote_asset"] = "https://example.invalid"
        rep = report_of(bundle(account))
        self.assertIn("turnwarp-local", rep["by_code"])

    def test_outputs_and_rendered_block(self):
        data = bundle()
        data["outputs"]["sheet"]["hash"] = "0" * 64
        rep = report_of(data)
        self.assertIn("turnwarp-ship", rep["by_code"])

        data = bundle()
        data["rendered"]["poses"] = 99
        rep = report_of(data)
        self.assertIn("turnwarp-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["turnwarp_verified"])

    def test_accepted_waiver(self):
        data = bundle(loose_displacement)
        data["accepted"] = [{
            "code": "turnwarp-loose-displacement",
            "reason": "loose displacement ceiling accepted"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [{
            "code": "turnwarp-loose-displacement"}]
        rep = report_of(data)
        self.assertIn("turnwarp-accept-no-reason",
                      rep["by_code"])
        data["accepted"] = [{
            "code": "turnwarp-nope", "reason": "x"}]
        rep = report_of(data)
        self.assertIn("turnwarp-accept-unknown-code",
                      rep["by_code"])

    def test_coverage_eleven(self):
        cov = turnwarp.turnwarp_coverage()
        self.assertEqual(cov["total"], 11)
        self.assertEqual(cov["enforced"], 11)
        self.assertEqual(cov["guarantees"], [
            "lattice", "turn", "tilt", "identity",
            "monotonic", "measure", "limits",
            "deterministic", "licence", "local", "ship"])

    def test_text_and_check(self):
        plan = turnwarp.turnwarp_plan(bundle())
        check = turnwarp.turnwarp_check(plan)
        self.assertTrue(check["ok"])
        text = turnwarp.turnwarp_text(plan)
        self.assertIn("turnwarp_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            turnwarp.turnwarp_check({})
        self.assertEqual(str(ctx.exception),
                         "not a turnwarp_plan dict")

    def test_handler_measure_and_declared(self):
        handler = turnwarp.HANDLERS["film.turnwarp"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["turnwarp_ready"])
        self.assertEqual(
            measured["rendered"]["compile_hash"],
            COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        unwrapped = handler({"bundle": bundle()})
        self.assertEqual(unwrapped["mode"], "declared")
        self.assertTrue(unwrapped["turnwarp_ready"])

    def test_handler_rejects(self):
        handler = turnwarp.HANDLERS["film.turnwarp"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class TurnwarpRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.turnwarp", turnwarp.HANDLERS)
        self.assertIn("film.turnwarp", turnwarp.INFO)
        self.assertEqual(turnwarp.CAPABILITY, "film.turnwarp")
        from white_rose import core
        self.assertEqual(len(core.HANDLERS), 412)
        self.assertIn("film.turnwarp", core.HANDLERS)

    def test_factory_binding(self):
        self.assertEqual(turnwarp.turnwarp_check.__name__,
                         "turnwarp_check")
        self.assertEqual(turnwarp.turnwarp_check.__module__,
                         "white_rose.turnwarp")
        self.assertIn("turnwarp_plan",
                      turnwarp.turnwarp_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/turnwarp_demo.json",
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
            report_sha(demo["turnwarp_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["turnwarp_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["turnwarp_failure"]), BAD_SHA)


if __name__ == "__main__":
    unittest.main()
