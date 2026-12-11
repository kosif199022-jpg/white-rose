"""اختبارات بوابة film.snaplook (النظرة الملتقطة).

نظرات إثبات القلم الحي نفسه (فجر paintback
24×18، ثلاث نظرات على شمس/توهج/نهائي)؛ قاموس
التقرير وهاشاته وSVG معاد إنتاجها حرفيًا: الجيدة
sha a27ad7ed… والسيئة 35efdbc2… (4 أخطاء
وتحذيران) والتحذيرية d58233c4…
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, paintback, snaplook

PEN_GOOD_SHA = ("a27ad7eda1ff7973f804f5bff45f8601e1b56f"
                "55c9cac34767d9787d8c47c815")
PEN_BAD_SHA = ("35efdbc25134dd7fe980a1fa6606a4d43c10db0"
               "19bde50076092d1a9a0eb7024")
PEN_WARN_SHA = ("d58233c494a38e061781da84a9d4eca3f410e8"
                "c3f349d003b27d71f573fdc038")
PEN_SVG_SHA = ("af8d8b92ae99e3f3b84ab8c441300a7a0643164"
               "a2c0ed639e33d4cc65234b9e8")


def canvas():
    return {"width": 24, "height": 18,
            "background": "#101018",
            "layers": [
                {"name": "human-sketch",
                 "author": "human", "locked": True},
                {"name": "paint", "author": "agent"}]}


def steps():
    data = [
        {"tool": "fill", "name": "sky", "layer": "paint",
         "rect": [0, 0, 24, 10], "colour": "#2A4A7F"},
        {"tool": "brush", "name": "sun arc",
         "layer": "paint", "colour": "#F2C14E",
         "radius": 1.6,
         "points": [[4, 8, 0.5], [8, 4, 0.9],
                    [12, 3, 1.0], [16, 4, 0.9],
                    [20, 8, 0.5]]},
        {"tool": "add_layer", "name": "glow"},
        {"tool": "brush", "name": "glow stroke",
         "layer": "glow", "colour": "#E4572E",
         "radius": 2.2,
         "points": [[12, 5, 0.4], [12, 7, 0.6]]},
        {"tool": "filter", "name": "soften glow",
         "layer": "glow", "kind": "blur"},
        {"tool": "brush", "name": "bad stroke",
         "layer": "paint", "colour": "#000000",
         "radius": 3.0,
         "points": [[2, 16, 1.0], [22, 16, 1.0]]},
        {"tool": "undo", "name": "undo bad stroke"},
    ]
    first = paintback.paintback_compile(
        canvas(), data,
        live_view="http://localhost:8765")
    data[0]["seen_sha"] = first["initial_picture_sha256"]
    for i in range(1, len(data)):
        data[i]["seen_sha"] = \
            first["journal"][i - 1]["picture_sha256"]
    return data


def looks():
    return [
        {"id": "sun", "after_step": 1,
         "crop": [0, 0, 24, 12], "zoom": 3,
         "purpose": "sun arc shape"},
        {"id": "glow", "after_step": 3,
         "crop": [7, 1, 11, 11], "zoom": 4,
         "purpose": "glow centre"},
        {"id": "final", "after_step": 6,
         "crop": [0, 0, 24, 18], "zoom": 2,
         "purpose": "whole dawn, bad stroke gone"}]


def bundle(**over):
    data = {"film": {"name": "dawn-paint"},
            "licence": "contract-only",
            "canvas": canvas(), "steps": steps(),
            "looks": looks(), "status": "completed",
            "accepted": []}
    data.update(over)
    try:
        data["rendered"] = snaplook.snaplook_compile(
            data["canvas"], data["steps"], data["looks"],
            data.get("min_zoom", 2.0))
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def codes(result, severity=None):
    return {f["code"] for f in result["findings"]
            if severity is None
            or f["severity"] == severity}


class SnaplookCompileTests(unittest.TestCase):
    def test_proof_looks_measured(self):
        req = snaplook.snaplook_compile(
            canvas(), steps(), looks())
        self.assertEqual(req["sha256"], PEN_GOOD_SHA)
        self.assertEqual(req["stats"]["looks"], 3)
        self.assertEqual(req["stats"]["steps"], 7)
        self.assertTrue(req["stats"]["final_looked"])
        self.assertEqual(
            req["stats"]["mean_change_coverage"], 1.0)
        self.assertEqual(
            req["stats"]["uncovered_change_steps"], [])
        for look in req["looks"]:
            self.assertEqual(look["change_coverage"], 1.0)
            self.assertFalse(look["blank"])
            self.assertEqual(len(look["crop_sha256"]), 64)

    def test_crop_pixels_and_display(self):
        req = snaplook.snaplook_compile(
            canvas(), steps(), looks())
        sun = req["looks"][0]
        self.assertEqual(sun["display_px"], [72, 36])
        self.assertGreater(sun["ink_coverage"], 0.5)
        self.assertGreater(sun["distinct_colours"], 1)
        self.assertGreater(sun["edge_density"], 0.0)
        self.assertEqual(req["stats"]["distinct_crops"], 3)

    def test_blank_corner_look(self):
        corner = [{"id": "corner", "after_step": 0,
                   "crop": [0, 12, 4, 4], "zoom": 3,
                   "purpose": "corner"}]
        req = snaplook.snaplook_compile(
            canvas(), steps(), corner)
        self.assertTrue(req["looks"][0]["blank"])
        self.assertEqual(req["stats"]["blank_looks"], 1)
        self.assertFalse(req["stats"]["final_looked"])
        self.assertEqual(req["sha256"], PEN_BAD_SHA)

    def test_invalid_inputs_refused(self):
        bad_looks = [
            [],
            [{"id": "a", "after_step": 9,
              "crop": [0, 0, 4, 4]}],
            [{"id": "a", "after_step": 0,
              "crop": [20, 0, 8, 4]}],
            [{"id": "a", "after_step": 0,
              "crop": [0, 0, 0, 4]}],
            [{"id": "a", "after_step": 0,
              "crop": [0, 0, 4, 4], "zoom": 99}],
            [{"id": "a", "after_step": 0,
              "crop": [0, 0, 4, 4]},
             {"id": "a", "after_step": 1,
              "crop": [0, 0, 4, 4]}],
            ["nope"],
        ]
        for data in bad_looks:
            with self.assertRaises(ValueError):
                snaplook.snaplook_compile(
                    canvas(), steps(), data)
        with self.assertRaises(ValueError):
            snaplook.snaplook_compile(
                canvas(), steps(), looks(), min_zoom=99)

    def test_svg_and_png(self):
        svg = snaplook.snaplook_svg_text(
            canvas(), steps(), looks())
        self.assertEqual(
            hashlib.sha256(svg.encode()).hexdigest(),
            PEN_SVG_SHA)
        png = snaplook.snaplook_png_bytes(
            canvas(), steps(), looks())
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(),
            "00e4ae84f7617ce82f0d359db3f8f4e89f51bd19a99"
            "fe2f0427e84ecbb6a3720")


class SnaplookGateTests(unittest.TestCase):
    def test_good_ships(self):
        result = snaplook.snaplook_check(
            snaplook.snaplook_plan(bundle()))
        self.assertTrue(result["ok"])
        self.assertTrue(result["snaplook_ready"])
        self.assertEqual(result["errors"], 0)
        self.assertEqual(result["warnings"], 0)
        self.assertEqual(result["facts"]["sha256"],
                         PEN_GOOD_SHA)

    def test_bad_blocks(self):
        corner = [{"id": "corner", "after_step": 0,
                   "crop": [0, 12, 4, 4], "zoom": 3,
                   "purpose": "corner"}]
        result = snaplook.snaplook_check(
            snaplook.snaplook_plan(bundle(
                licence="GPL-3.0", looks=corner)))
        self.assertFalse(result["ok"])
        self.assertEqual(result["errors"], 4)
        self.assertEqual(result["warnings"], 2)
        self.assertEqual(
            codes(result, "error"),
            {"snaplook-licence",
             "snaplook-final-not-looked",
             "snaplook-change-uncovered",
             "snaplook-all-blank"})
        self.assertEqual(result["facts"]["sha256"],
                         PEN_BAD_SHA)

    def test_warn_low_zoom(self):
        data = looks()
        data[0]["zoom"] = 1
        result = snaplook.snaplook_check(
            snaplook.snaplook_plan(bundle(looks=data)))
        self.assertTrue(result["ok"])
        self.assertEqual(result["warnings"], 1)
        self.assertEqual(codes(result, "warning"),
                         {"snaplook-low-zoom"})
        self.assertEqual(result["facts"]["sha256"],
                         PEN_WARN_SHA)

    def test_undeclared_film_and_status(self):
        result = snaplook.snaplook_check(
            snaplook.snaplook_plan(bundle(
                film={}, status="failed")))
        self.assertIn("snaplook-film-undeclared",
                      codes(result, "error"))
        self.assertIn("snaplook-output-failed",
                      codes(result, "error"))
        result = snaplook.snaplook_check(
            snaplook.snaplook_plan(bundle(
                status="shipped")))
        self.assertIn("snaplook-status-unknown",
                      codes(result, "error"))

    def test_purpose_missing_and_blank_warning(self):
        data = copy.deepcopy(looks())
        data[0]["purpose"] = ""
        data.append({"id": "corner", "after_step": 6,
                     "crop": [0, 12, 4, 4], "zoom": 3,
                     "purpose": "corner"})
        result = snaplook.snaplook_check(
            snaplook.snaplook_plan(bundle(looks=data)))
        self.assertIn("snaplook-purpose-missing",
                      codes(result, "warning"))
        self.assertIn("snaplook-blank-look",
                      codes(result, "warning"))

    def test_rendered_mismatch_and_incomplete(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                width=99)
        result = snaplook.snaplook_check(
            snaplook.snaplook_plan(data))
        self.assertIn("snaplook-rendered-mismatch",
                      codes(result, "error"))
        self.assertFalse(result["snaplook_ready"])
        data = bundle()
        del data["rendered"]
        result = snaplook.snaplook_check(
            snaplook.snaplook_plan(data))
        self.assertFalse(result["complete"])
        self.assertFalse(result["snaplook_ready"])

    def test_invalid_input_finding(self):
        result = snaplook.snaplook_check(
            snaplook.snaplook_plan(bundle(looks=[])))
        self.assertIn("snaplook-invalid-input",
                      codes(result, "error"))

    def test_accepted_waiver(self):
        data = looks()
        data[0]["zoom"] = 1
        waived = snaplook.snaplook_check(
            snaplook.snaplook_plan(bundle(
                looks=data,
                accepted=[{
                    "code": "snaplook-low-zoom",
                    "reason": "overview look"}])))
        self.assertEqual(waived["warnings"], 0)
        self.assertEqual(waived["waived"],
                         ["snaplook-low-zoom"])
        bad = snaplook.snaplook_check(
            snaplook.snaplook_plan(bundle(
                looks=data,
                accepted=[{"code": "snaplook-low-zoom"},
                          {"code": "snaplook-nope",
                           "reason": "x"}])))
        self.assertIn("snaplook-accept-no-reason",
                      codes(bad, "error"))
        self.assertIn("snaplook-accept-unknown-code",
                      codes(bad, "error"))

    def test_check_rederives_and_rejects_foreign(self):
        plan = snaplook.snaplook_plan(
            bundle(licence="GPL-3.0"))
        plan["findings"] = []
        self.assertEqual(
            snaplook.snaplook_check(plan)["errors"], 1)
        with self.assertRaises(ValueError):
            snaplook.snaplook_check({"kind": "particles"})
        with self.assertRaises(ValueError):
            snaplook.snaplook_plan("nope")

    def test_report_and_text(self):
        plan = snaplook.snaplook_plan(bundle())
        self.assertEqual(
            snaplook.snaplook_report(plan)["by_code"], {})
        self.assertIn("SHIPS",
                      snaplook.snaplook_text(plan))
        coverage = snaplook.snaplook_coverage()
        self.assertEqual(coverage["enforced"], 6)
        self.assertEqual(coverage["guarantees"][0],
                         "declared")


class SnaplookRegistrationTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.snaplook", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 292)

    def test_measure_mode(self):
        payload = bundle()
        del payload["rendered"]
        out = core.HANDLERS["film.snaplook"](payload)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["snaplook_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_GOOD_SHA)

    def test_declared_mode(self):
        out = core.HANDLERS["film.snaplook"](bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"],
                         "film.snaplook")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            core.HANDLERS["film.snaplook"]({"film": {}})

    def test_demo_file_hash(self):
        with open("examples/snaplook_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 205)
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
            demo["snaplook_warnings"]["facts"]["sha256"],
            PEN_WARN_SHA)
        self.assertEqual(
            demo["snaplook_failure"]["errors"], 4)
        self.assertEqual(
            demo["snaplook_failure"]["facts"]["sha256"],
            PEN_BAD_SHA)


if __name__ == "__main__":
    unittest.main()
