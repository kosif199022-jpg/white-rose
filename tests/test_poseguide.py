"""اختبارات بوابة film.poseguide (دليل الوضعية).

وضعية إثبات القلم الحي نفسها (فجر 720×1280، 17
مفصلًا، 7.2 وحدة رأس واقعية)؛ قاموس التقرير
وهاشاته معاد إنتاجها حرفيًا: الجيدة sha 99f9bfbf…
والسيئة 9ce93914… (خطآن) والتحذيرية 21ec45c1…
وقاموس الدليل وSVG مطابقان.
"""
import hashlib
import json
import unittest

from white_rose import core, poseguide

PEN_GOOD_SHA = ("99f9bfbf84c5edf5310ca439da271a3aba2e95"
                "7f1a11cf8192c76747b106d1e4")
PEN_BAD_SHA = ("9ce9391458fbb339e07ef2e65db732e6bb038f"
               "03e3823a8e1b708ee3e4e2eb2a")
PEN_WARN_SHA = ("21ec45c19c6067138bf45ea99d52b3165a159c"
                "f6457e2f11c83ca16b6674a310")
PEN_SVG_SHA = ("5f4215d119969e67835243ae4f5cb2492d9d147"
               "5c80099af87c06fb456962ac2")


def canvas():
    return {"width": 720, "height": 1280}


def joints():
    return {"head_top": [0.5, 0.05], "chin": [0.5, 0.175],
            "neck": [0.5, 0.20], "chest": [0.5, 0.32],
            "pelvis": [0.5, 0.52],
            "shoulder_l": [0.38, 0.22],
            "shoulder_r": [0.62, 0.22],
            "elbow_l": [0.34, 0.345],
            "elbow_r": [0.66, 0.345],
            "wrist_l": [0.32, 0.47],
            "wrist_r": [0.68, 0.47],
            "hip_l": [0.44, 0.54], "hip_r": [0.56, 0.54],
            "knee_l": [0.43, 0.74], "knee_r": [0.57, 0.74],
            "ankle_l": [0.43, 0.95],
            "ankle_r": [0.57, 0.95]}


def bundle(**over):
    data = {"film": {"name": "dawn-pose"},
            "licence": "MIT",
            "canvas": canvas(), "joints": joints(),
            "style": "realistic", "bones": None,
            "ground_y": 0.95, "horizon_y": 0.45,
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = poseguide.poseguide_compile(
            data["canvas"], data["joints"],
            style=data["style"], bones=data["bones"],
            ground_y=data["ground_y"],
            horizon_y=data["horizon_y"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def codes(result, severity=None):
    return {f["code"] for f in result["findings"]
            if severity is None
            or f["severity"] == severity}


class PoseguideCompileTests(unittest.TestCase):
    def test_measures_heads_symmetry_balance(self):
        req = poseguide.poseguide_compile(
            canvas(), joints(),
            ground_y=0.95, horizon_y=0.45)
        self.assertEqual(req["height_head_units"], 7.2)
        self.assertTrue(req["proportion_ok"])
        self.assertEqual(req["max_asymmetry"], 0.0)
        self.assertEqual(
            req["balance_offset_head_units"], 0.0)
        self.assertEqual(req["joint_count"], 17)
        self.assertEqual(req["bone_count"], 16)
        self.assertGreaterEqual(len(req["grid_lines"]), 8)
        self.assertGreater(
            req["segments"]["thigh"]["left_head_units"],
            1.5)
        self.assertEqual(req["sha256"], PEN_GOOD_SHA)

    def test_angles_and_foreshorten(self):
        pts = joints()
        pts["wrist_l"] = [0.36, 0.24]
        req = poseguide.poseguide_compile(canvas(), pts)
        self.assertLess(req["angles_deg"]["elbow_l"], 25)
        self.assertIn("elbow_l", req["folded_joints"])
        pts["wrist_l"] = [0.35, 0.36]
        req = poseguide.poseguide_compile(canvas(), pts)
        self.assertIn("forearm_l", req["foreshortened"])

    def test_missing_joint_refused(self):
        pts = joints()
        del pts["knee_l"]
        with self.assertRaisesRegex(
                ValueError, "missing required joints"):
            poseguide.poseguide_compile(canvas(), pts)

    def test_outside_and_unknown_style_refused(self):
        pts = joints()
        pts["wrist_r"] = [1.2, 0.5]
        with self.assertRaisesRegex(ValueError, "outside"):
            poseguide.poseguide_compile(canvas(), pts)
        with self.assertRaisesRegex(ValueError, "not one of"):
            poseguide.poseguide_compile(
                canvas(), joints(), style="giant")

    def test_unknown_bone_refused(self):
        with self.assertRaisesRegex(
                ValueError, "two distinct joints"):
            poseguide.poseguide_compile(
                canvas(), joints(),
                bones=[["neck", "tail"]])

    def test_bool_and_nan_joint_refused(self):
        pts = joints()
        pts["wrist_l"] = [True, 0.47]
        with self.assertRaisesRegex(
                ValueError, "must be a number"):
            poseguide.poseguide_compile(canvas(), pts)
        pts["wrist_l"] = [float("nan"), 0.47]
        with self.assertRaisesRegex(ValueError, "outside"):
            poseguide.poseguide_compile(canvas(), pts)

    def test_degenerate_head_refused(self):
        pts = joints()
        pts["chin"] = [0.5, 0.051]
        with self.assertRaisesRegex(
                ValueError, "head unit is degenerate"):
            poseguide.poseguide_compile(canvas(), pts)

    def test_custom_bones_kept(self):
        req = poseguide.poseguide_compile(
            canvas(), joints(),
            bones=[["neck", "pelvis"]],
            ground_y=0.95)
        self.assertEqual(req["bones"],
                         [["neck", "pelvis"]])
        self.assertEqual(req["bone_count"], 1)

    def test_svg_and_png_generated(self):
        svg = poseguide.poseguide_svg_text(
            canvas(), joints(),
            ground_y=0.95, horizon_y=0.45)
        self.assertTrue(svg.startswith("<svg"))
        self.assertIn("knee_l", svg)
        self.assertNotIn("100%%", svg)
        self.assertEqual(
            hashlib.sha256(svg.encode()).hexdigest(),
            PEN_SVG_SHA)
        png = poseguide.poseguide_png_bytes(
            canvas(), joints(),
            ground_y=0.95, horizon_y=0.45)
        self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")
        self.assertGreater(len(png), 2000)


class PoseguideGateTests(unittest.TestCase):
    def test_good_ships(self):
        result = poseguide.poseguide_check(
            poseguide.poseguide_plan(bundle()))
        self.assertTrue(result["ok"])
        self.assertEqual(result["warnings"], 0)
        self.assertTrue(result["poseguide_ready"])
        self.assertEqual(result["coverage"]["total"], 6)
        self.assertEqual(result["facts"]["sha256"],
                         PEN_GOOD_SHA)

    def test_bad_blocks_two_errors(self):
        result = poseguide.poseguide_report(
            poseguide.poseguide_plan(bundle(
                style="chibi", licence="GPL-3.0")))
        self.assertEqual(result["errors"], 2)
        self.assertFalse(result["poseguide_ready"])
        self.assertEqual(result["by_code"], {
            "poseguide-licence": 1,
            "poseguide-proportion": 1})
        self.assertEqual(result["facts"]["sha256"],
                         PEN_BAD_SHA)
        self.assertIn("BLOCKED", result["text"])

    def test_warn_no_ground_ships(self):
        result = poseguide.poseguide_check(
            poseguide.poseguide_plan(
                bundle(ground_y=None)))
        self.assertTrue(result["ok"])
        self.assertTrue(result["poseguide_ready"])
        self.assertEqual(codes(result),
                         {"poseguide-no-ground"})
        self.assertEqual(result["facts"]["sha256"],
                         PEN_WARN_SHA)

    def test_asymmetry_and_balance_block(self):
        pts = joints()
        pts["pelvis"] = [0.75, 0.52]
        pts["wrist_l"] = [0.34, 0.36]
        result = poseguide.poseguide_check(
            poseguide.poseguide_plan(bundle(joints=pts)))
        self.assertIn("poseguide-balance",
                      codes(result, "error"))
        self.assertIn("poseguide-asymmetry",
                      codes(result, "error"))

    def test_ground_gap_and_foreshorten_warn(self):
        pts = joints()
        pts["wrist_l"] = [0.35, 0.36]
        result = poseguide.poseguide_check(
            poseguide.poseguide_plan(
                bundle(joints=pts, ground_y=0.80)))
        self.assertIn("poseguide-ground-gap",
                      codes(result, "warning"))
        self.assertIn("poseguide-foreshortened",
                      codes(result, "warning"))

    def test_tampered_rendered_blocks(self):
        data = bundle()
        data["rendered"] = dict(
            data["rendered"], height_head_units=9.9)
        result = poseguide.poseguide_check(
            poseguide.poseguide_plan(data))
        self.assertEqual(result["errors"], 1)
        self.assertEqual(result["findings"][0]["code"],
                         "poseguide-rendered-mismatch")

    def test_undeclared_film_and_status(self):
        result = poseguide.poseguide_check(
            poseguide.poseguide_plan(
                bundle(film={}, status="done")))
        self.assertIn("poseguide-film-undeclared",
                      codes(result, "error"))
        self.assertIn("poseguide-status-unknown",
                      codes(result, "error"))
        failed = poseguide.poseguide_check(
            poseguide.poseguide_plan(
                bundle(status="failed")))
        self.assertIn("poseguide-output-failed",
                      codes(failed, "error"))

    def test_invalid_input_blocks(self):
        pts = joints()
        del pts["ankle_l"]
        result = poseguide.poseguide_check(
            poseguide.poseguide_plan(bundle(joints=pts)))
        self.assertIn("poseguide-invalid-input",
                      codes(result, "error"))
        self.assertFalse(result["poseguide_ready"])

    def test_accepted_waiver_needs_reason_and_code(self):
        waived = poseguide.poseguide_check(
            poseguide.poseguide_plan(bundle(
                ground_y=None,
                accepted=[{"code": "poseguide-no-ground",
                           "reason": "floating dream"}])))
        self.assertEqual(waived["warnings"], 0)
        self.assertEqual(waived["waived"],
                         ["poseguide-no-ground"])
        bad = poseguide.poseguide_check(
            poseguide.poseguide_plan(bundle(
                ground_y=None,
                accepted=[{"code": "poseguide-no-ground"},
                          {"code": "poseguide-nope",
                           "reason": "x"}])))
        self.assertIn("poseguide-accept-no-reason",
                      codes(bad, "error"))
        self.assertIn("poseguide-accept-unknown-code",
                      codes(bad, "error"))

    def test_check_rederives_and_rejects_foreign(self):
        plan = poseguide.poseguide_plan(
            bundle(licence="GPL-3.0"))
        plan["findings"] = []
        self.assertEqual(
            poseguide.poseguide_check(plan)["errors"], 1)
        with self.assertRaises(ValueError):
            poseguide.poseguide_check({"kind": "brushstudio"})
        with self.assertRaises(ValueError):
            poseguide.poseguide_plan("nope")

    def test_report_and_text(self):
        plan = poseguide.poseguide_plan(bundle())
        self.assertEqual(
            poseguide.poseguide_report(plan)["by_code"], {})
        self.assertIn("SHIPS",
                      poseguide.poseguide_text(plan))
        coverage = poseguide.poseguide_coverage()
        self.assertEqual(coverage["enforced"], 6)
        self.assertEqual(
            coverage["guarantees"][0], "declared")


class PoseguideRegistrationTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.poseguide", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 309)

    def test_measure_mode(self):
        payload = bundle()
        del payload["rendered"]
        out = core.HANDLERS["film.poseguide"](payload)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["poseguide_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_GOOD_SHA)

    def test_declared_mode(self):
        out = core.HANDLERS["film.poseguide"](bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"],
                         "film.poseguide")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            core.HANDLERS["film.poseguide"]({"film": {}})

    def test_demo_file_hash(self):
        with open("examples/poseguide_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 194)
        body = {k: v for k, v in demo.items()
                if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(
            demo["sample_application"]["sha256"],
            PEN_GOOD_SHA)
        self.assertEqual(
            demo["poseguide_warnings"]["facts"]["sha256"],
            PEN_WARN_SHA)
        self.assertEqual(
            demo["poseguide_failure"]["errors"], 2)
        self.assertEqual(
            demo["poseguide_failure"]["facts"]["sha256"],
            PEN_BAD_SHA)


if __name__ == "__main__":
    unittest.main()
