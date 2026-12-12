"""اختبارات بوابة film.scatter (التوزيع الحتمي).

توزيع إثبات القلم الحي نفسه (فجر 720×1280، 220
ورقة ببذرة 20261210، مسافة دنيا 28، استبعاد
شخصيات)؛ قاموس التقرير وهاشاته معاد إنتاجها
حرفيًا: الجيدة sha 7063c79d… والسيئة 9ad5f4e0…
(خطآن) والتحذيرية 3d8075af… وقاموس المواضع وSVG
مطابقان.
"""
import hashlib
import json
import unittest

from white_rose import core, scatter

PEN_GOOD_SHA = ("7063c79dc3bda0545014815c3acedcedd3b409"
                "68d2c66f04599d3fe6b55c7296")
PEN_BAD_SHA = ("9ad5f4e0606e03093001056ea050716c5c7551"
               "f3aa543d88433bef1732513bed")
PEN_WARN_SHA = ("3d8075af7bcefb684ec9e2fa24a7ff938f603d"
                "d12f9515c1cac8c924e366762d")
PEN_SVG_SHA = ("42c7a4466d75fc6a99a606e180c8f100aed1042"
               "dda4a40a78f6e79c169ad6988")


def canvas():
    return {"width": 720, "height": 1280}


def kwargs():
    return {"region": {"x": 0.03, "y": 0.04,
                       "w": 0.94, "h": 0.92},
            "count": 220, "seed": 20261210,
            "min_distance": 28.0,
            "size_range": (3.0, 9.0),
            "rotation_range": (-35.0, 35.0),
            "opacity_range": (0.35, 0.95),
            "shape": "leaf",
            "colours": ["#f2c14e", "#f6ead2",
                        "#e58aa5", "#9fc98f"],
            "falloff": "linear-y", "perspective": True,
            "exclusions": [{"x": 0.36, "y": 0.38,
                            "w": 0.28, "h": 0.42}],
            "margin": 12.0}


def bundle(**over):
    data = {"film": {"name": "dawn-scatter"},
            "licence": "MIT", "canvas": canvas(),
            "status": "completed", "accepted": []}
    data.update(kwargs())
    data.update(over)
    try:
        data["rendered"] = scatter.scatter_compile(
            data["canvas"],
            **{k: data[k] for k in kwargs()})
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def codes(result, severity=None):
    return {f["code"] for f in result["findings"]
            if severity is None
            or f["severity"] == severity}


class ScatterCompileTests(unittest.TestCase):
    def test_deterministic_same_seed(self):
        a = scatter.scatter_compile(canvas(), **kwargs())
        b = scatter.scatter_compile(canvas(), **kwargs())
        self.assertEqual(a, b)
        self.assertEqual(a["sha256"], PEN_GOOD_SHA)
        self.assertEqual(a["stats"]["placed"], 220)

    def test_different_seed_differs(self):
        a = scatter.scatter_compile(canvas(), **kwargs())
        b = scatter.scatter_compile(
            canvas(), **dict(kwargs(), seed=7))
        self.assertNotEqual(a["sha256"], b["sha256"])
        self.assertNotEqual(a["placements"],
                            b["placements"])

    def test_min_distance_and_exclusions_hold(self):
        req = scatter.scatter_compile(canvas(), **kwargs())
        self.assertGreaterEqual(
            req["stats"]["min_pair_distance"], 28.0)
        self.assertEqual(
            req["stats"]["exclusion_violations"], 0)
        for p in req["placements"]:
            self.assertFalse(
                0.36 * 720 <= p["x_px"] <= 0.64 * 720
                and 0.38 * 1280 <= p["y_px"] <= 0.80 * 1280)

    def test_falloff_band_ordering(self):
        req = scatter.scatter_compile(canvas(), **kwargs())
        bands = req["stats"]["band_counts"]
        self.assertGreater(bands[2], bands[1])
        self.assertGreater(bands[1], bands[0])
        radial = scatter.scatter_compile(
            canvas(), **dict(kwargs(), falloff="radial",
                             perspective=False))
        self.assertGreater(
            radial["stats"]["centre_density"],
            radial["stats"]["outer_density"])

    def test_perspective_size_grows_with_y(self):
        req = scatter.scatter_compile(canvas(), **kwargs())
        self.assertGreater(
            req["stats"]["size_y_correlation"], 0.3)
        self.assertGreater(
            req["stats"]["mean_size_bottom"],
            req["stats"]["mean_size_top"] * 1.4)
        for p in req["placements"]:
            self.assertGreaterEqual(p["rotation"], -35.0)
            self.assertLessEqual(p["rotation"], 35.0)
            self.assertGreaterEqual(p["opacity"], 0.35)
            self.assertLessEqual(p["opacity"], 0.95)

    def test_invalid_inputs_refused(self):
        with self.assertRaisesRegex(ValueError,
                                    "count must be"):
            scatter.scatter_compile(canvas(), count=5001)
        with self.assertRaisesRegex(ValueError,
                                    "not one of"):
            scatter.scatter_compile(canvas(),
                                    falloff="diagonal")
        with self.assertRaisesRegex(ValueError,
                                    "exclusions must be"):
            scatter.scatter_compile(
                canvas(),
                exclusions=[{"x": 0, "y": 0, "w": 0.1,
                             "h": 0.1}] * 65)
        with self.assertRaisesRegex(ValueError,
                                    "inside the canvas"):
            scatter.scatter_compile(
                canvas(),
                region={"x": 0.9, "y": 0, "w": 0.5,
                        "h": 0.5})
        with self.assertRaisesRegex(ValueError,
                                    "seed must be an int"):
            scatter.scatter_compile(canvas(), seed=True)
        with self.assertRaisesRegex(ValueError, "colours"):
            scatter.scatter_compile(canvas(),
                                    colours=["red"])

    def test_svg_and_png_generated(self):
        svg = scatter.scatter_svg_text(canvas(), **kwargs())
        self.assertTrue(svg.startswith("<svg"))
        self.assertEqual(svg.count("<polygon"), 220)
        self.assertNotIn("100%%", svg)
        self.assertEqual(
            hashlib.sha256(svg.encode()).hexdigest(),
            PEN_SVG_SHA)
        png = scatter.scatter_png_bytes(canvas(), **kwargs())
        self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")
        self.assertGreater(len(png), 2000)
        self.assertEqual(
            png, scatter.scatter_png_bytes(canvas(),
                                           **kwargs()))


class ScatterGateTests(unittest.TestCase):
    def test_good_ships(self):
        result = scatter.scatter_check(
            scatter.scatter_plan(bundle()))
        self.assertTrue(result["ok"])
        self.assertEqual(result["warnings"], 0)
        self.assertTrue(result["scatter_ready"])
        self.assertEqual(result["coverage"]["total"], 6)
        self.assertEqual(result["facts"]["sha256"],
                         PEN_GOOD_SHA)

    def test_bad_blocks_two_errors(self):
        result = scatter.scatter_report(
            scatter.scatter_plan(bundle(
                min_distance=220.0, licence="GPL-3.0")))
        self.assertEqual(result["errors"], 2)
        self.assertFalse(result["scatter_ready"])
        self.assertEqual(result["by_code"], {
            "scatter-licence": 1,
            "scatter-shortfall": 1})
        self.assertEqual(result["facts"]["sha256"],
                         PEN_BAD_SHA)
        self.assertIn("BLOCKED", result["text"])

    def test_warn_no_exclusions_ships(self):
        result = scatter.scatter_check(
            scatter.scatter_plan(bundle(exclusions=[])))
        self.assertTrue(result["ok"])
        self.assertTrue(result["scatter_ready"])
        self.assertEqual(codes(result),
                         {"scatter-no-exclusions"})
        self.assertEqual(result["facts"]["sha256"],
                         PEN_WARN_SHA)

    def test_seed_undeclared_warns(self):
        result = scatter.scatter_check(
            scatter.scatter_plan(bundle(seed=None)))
        self.assertIn("scatter-seed-undeclared",
                      codes(result, "warning"))

    def test_uniform_perspective_warns(self):
        result = scatter.scatter_check(
            scatter.scatter_plan(bundle(
                falloff="uniform", perspective=True)))
        self.assertIn("scatter-uniform-perspective",
                      codes(result, "warning"))

    def test_tampered_rendered_blocks(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"], seed=999)
        result = scatter.scatter_check(
            scatter.scatter_plan(data))
        self.assertEqual(result["errors"], 1)
        self.assertEqual(result["findings"][0]["code"],
                         "scatter-rendered-mismatch")

    def test_undeclared_film_and_status(self):
        result = scatter.scatter_check(
            scatter.scatter_plan(
                bundle(film={}, status="done")))
        self.assertIn("scatter-film-undeclared",
                      codes(result, "error"))
        self.assertIn("scatter-status-unknown",
                      codes(result, "error"))
        failed = scatter.scatter_check(
            scatter.scatter_plan(bundle(status="failed")))
        self.assertIn("scatter-output-failed",
                      codes(failed, "error"))

    def test_invalid_input_blocks(self):
        result = scatter.scatter_check(
            scatter.scatter_plan(bundle(count=5001)))
        self.assertIn("scatter-invalid-input",
                      codes(result, "error"))
        self.assertFalse(result["scatter_ready"])

    def test_accepted_waiver_needs_reason_and_code(self):
        waived = scatter.scatter_check(
            scatter.scatter_plan(bundle(
                exclusions=[],
                accepted=[{
                    "code": "scatter-no-exclusions",
                    "reason": "empty sky"}])))
        self.assertEqual(waived["warnings"], 0)
        self.assertEqual(waived["waived"],
                         ["scatter-no-exclusions"])
        bad = scatter.scatter_check(
            scatter.scatter_plan(bundle(
                exclusions=[],
                accepted=[{"code": "scatter-no-exclusions"},
                          {"code": "scatter-nope",
                           "reason": "x"}])))
        self.assertIn("scatter-accept-no-reason",
                      codes(bad, "error"))
        self.assertIn("scatter-accept-unknown-code",
                      codes(bad, "error"))

    def test_check_rederives_and_rejects_foreign(self):
        plan = scatter.scatter_plan(
            bundle(licence="GPL-3.0"))
        plan["findings"] = []
        self.assertEqual(
            scatter.scatter_check(plan)["errors"], 1)
        with self.assertRaises(ValueError):
            scatter.scatter_check({"kind": "poseguide"})
        with self.assertRaises(ValueError):
            scatter.scatter_plan("nope")

    def test_report_and_text(self):
        plan = scatter.scatter_plan(bundle())
        self.assertEqual(
            scatter.scatter_report(plan)["by_code"], {})
        self.assertIn("SHIPS", scatter.scatter_text(plan))
        coverage = scatter.scatter_coverage()
        self.assertEqual(coverage["enforced"], 6)
        self.assertEqual(coverage["guarantees"][0],
                         "declared")


class ScatterRegistrationTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.scatter", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 367)

    def test_measure_mode(self):
        payload = bundle()
        del payload["rendered"]
        out = core.HANDLERS["film.scatter"](payload)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["scatter_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_GOOD_SHA)

    def test_declared_mode(self):
        out = core.HANDLERS["film.scatter"](bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"], "film.scatter")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            core.HANDLERS["film.scatter"]({"film": {}})

    def test_demo_file_hash(self):
        with open("examples/scatter_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 195)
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
            demo["scatter_warnings"]["facts"]["sha256"],
            PEN_WARN_SHA)
        self.assertEqual(demo["scatter_failure"]["errors"], 2)
        self.assertEqual(
            demo["scatter_failure"]["facts"]["sha256"],
            PEN_BAD_SHA)


if __name__ == "__main__":
    unittest.main()
