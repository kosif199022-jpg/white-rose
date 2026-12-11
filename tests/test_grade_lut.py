"""اختبارات بوابة تحويل التدرج إلى LUT ‏film.grade_lut
(دلتا القلم بعد 7ba084c حتى 27a2fcc)."""

import unittest

from white_rose import core, grade_lut

RECIPE = {"exposure_ev": -0.1, "contrast": 1.08,
          "saturation": 1.12, "temperature": 0.35, "tint": 0.08,
          "slope": [1.02, 1.0, 0.97], "offset": [0.008, 0.0, 0.0],
          "power": [1.0, 1.0, 1.04]}
# بكسلات لقطة فجر اصطناعية: سماء، بشرة، معطف عنابي، ظل، إضاءة
PIXELS = [[0.85, 0.62, 0.38], [0.72, 0.5, 0.34],
          [0.55, 0.38, 0.3], [0.42, 0.16, 0.2],
          [0.3, 0.12, 0.16], [0.18, 0.2, 0.28],
          [0.1, 0.12, 0.18], [0.62, 0.55, 0.48],
          [0.48, 0.42, 0.36], [0.35, 0.3, 0.26],
          [0.25, 0.22, 0.2], [0.15, 0.14, 0.13],
          [0.9, 0.78, 0.6], [0.66, 0.44, 0.3],
          [0.4, 0.28, 0.22], [0.22, 0.18, 0.24],
          [0.08, 0.09, 0.12], [0.58, 0.36, 0.24],
          [0.46, 0.3, 0.34], [0.33, 0.26, 0.3]]


_CACHE = {}


def measured(recipe=RECIPE, pixels=PIXELS, **over):
    key = repr(sorted(recipe.items()))
    if key not in _CACHE:
        _CACHE[key] = grade_lut.grade_lut_compile(
            recipe, title="dawn-gold")
    compiled = _CACHE[key]
    out = {k: v for k, v in compiled.items()
           if k not in ("cube", "entries")}
    out.update(grade_lut.grade_lut_measure(compiled, pixels))
    out["parse_errors"] = grade_lut.grade_lut_parse(
        compiled["cube"])["errors"]
    out.update(over)
    return out


def bundle(**over):
    base = {"film": {"name": "dua-reel-v3"},
            "source": {"look": "dawn-gold",
                       "still": "still_0042.png"},
            "measured": measured()}
    base.update(over)
    return base


def codes(plan):
    return [f["code"] for f in plan["findings"]]


class PixelTests(unittest.TestCase):
    def test_identity_recipe_is_neutral(self):
        self.assertEqual(
            grade_lut.grade_lut_pixel([0.2, 0.5, 0.8], {}),
            [0.2, 0.5, 0.8])

    def test_exposure_one_stop_doubles(self):
        out = grade_lut.grade_lut_pixel(
            [0.25, 0.25, 0.25], {"exposure_ev": 1.0})
        self.assertEqual(out, [0.5, 0.5, 0.5])

    def test_temperature_warms_red_cools_blue(self):
        out = grade_lut.grade_lut_pixel(
            [0.5, 0.5, 0.5], {"temperature": 1.0})
        self.assertGreater(out[0], 0.5)
        self.assertLess(out[2], 0.5)

    def test_zero_saturation_is_grey(self):
        out = grade_lut.grade_lut_pixel(
            [0.8, 0.2, 0.1], {"saturation": 0.0})
        self.assertAlmostEqual(out[0], out[1])
        self.assertAlmostEqual(out[1], out[2])

    def test_cdl_slope_offset_power(self):
        out = grade_lut.grade_lut_pixel(
            [0.25, 0.25, 0.25],
            {"slope": [2.0, 1.0, 1.0],
             "offset": [0.0, 0.1, 0.0],
             "power": [1.0, 1.0, 2.0]})
        self.assertEqual(out, [0.5, 0.35, 0.0625])

    def test_bad_recipe_values_ignored(self):
        recipe = grade_lut.normalise_recipe(
            {"contrast": "high", "slope": [1.0, 2.0],
             "tint": True})
        self.assertEqual(recipe["contrast"], 1.0)
        self.assertEqual(recipe["slope"], [1.0, 1.0, 1.0])
        self.assertEqual(recipe["tint"], 0.0)


class CompileParseApplyTests(unittest.TestCase):
    def test_compile_33_cube_shape_and_hash(self):
        compiled = grade_lut.grade_lut_compile(RECIPE)
        self.assertEqual(compiled["entry_count"], 33 ** 3)
        self.assertEqual(len(compiled["sha256"]), 64)
        self.assertTrue(compiled["cube"].startswith('TITLE "'))
        self.assertIn("LUT_3D_SIZE 33", compiled["cube"])

    def test_compile_is_deterministic(self):
        a = grade_lut.grade_lut_compile(RECIPE, size=17)
        b = grade_lut.grade_lut_compile(RECIPE, size=17)
        self.assertEqual(a["sha256"], b["sha256"])
        self.assertEqual(a["cube"], b["cube"])

    def test_compile_rejects_bad_size(self):
        with self.assertRaises(ValueError):
            grade_lut.grade_lut_compile(RECIPE, size=32)

    def test_parse_round_trip(self):
        compiled = grade_lut.grade_lut_compile(
            RECIPE, size=17, title="dawn-gold")
        parsed = grade_lut.grade_lut_parse(compiled["cube"])
        self.assertEqual(parsed["errors"], [])
        self.assertEqual(parsed["size"], 17)
        self.assertEqual(parsed["title"], "dawn-gold")
        self.assertEqual(parsed["entry_count"], 17 ** 3)

    def test_parse_reports_garbage(self):
        parsed = grade_lut.grade_lut_parse(
            "LUT_3D_SIZE 2\n0.1 0.2\nnope\n")
        self.assertTrue(parsed["errors"])
        self.assertIn("entries", " ".join(parsed["errors"]))

    def test_apply_identity_lut_returns_pixels(self):
        compiled = grade_lut.grade_lut_compile({}, size=17)
        out = grade_lut.grade_lut_apply(
            compiled["entries"], 17, PIXELS)
        for got, want in zip(out, PIXELS):
            for g, w in zip(got, want):
                self.assertAlmostEqual(g, w, places=6)

    def test_measure_identity_has_zero_error(self):
        compiled = grade_lut.grade_lut_compile({}, size=17)
        probe = grade_lut.grade_lut_measure(compiled, PIXELS)
        self.assertEqual(probe["mean_apply_error"], 0.0)
        self.assertEqual(probe["clipped_share"], 0.0)
        self.assertEqual(probe["samples"], len(PIXELS))

    def test_measure_dawn_recipe_is_faithful(self):
        probe = measured()
        self.assertLess(probe["mean_apply_error"], 0.002)
        self.assertEqual(probe["clipped_share"], 0.0)
        self.assertGreater(probe["mean_shift"], 0.0)


class GateTests(unittest.TestCase):
    def test_dawn_bundle_is_ready(self):
        plan = grade_lut.grade_lut_plan(bundle())
        self.assertEqual(plan["errors"], 0)
        self.assertEqual(plan["warnings"], 0)
        self.assertTrue(plan["grade_lut_ready"])
        self.assertTrue(plan["grade_lut_verified"])

    def test_undeclared_film_and_source_block(self):
        plan = grade_lut.grade_lut_plan(
            bundle(film={}, source={}))
        self.assertIn("grade-lut-film-undeclared", codes(plan))
        self.assertIn("grade-lut-source-undeclared", codes(plan))
        self.assertFalse(plan["complete"])
        self.assertFalse(plan["grade_lut_ready"])

    def test_recipe_out_of_range_blocks(self):
        bad = measured(recipe=dict(RECIPE, exposure_ev=3.0,
                                   slope=[2.0, 1.0, 1.0]))
        plan = grade_lut.grade_lut_plan(bundle(measured=bad))
        self.assertEqual(
            codes(plan).count("grade-lut-recipe-out-of-range"), 2)

    def test_invalid_size_and_entry_count_block(self):
        plan = grade_lut.grade_lut_plan(
            bundle(measured=measured(size=32)))
        self.assertIn("grade-lut-size-invalid", codes(plan))
        plan = grade_lut.grade_lut_plan(
            bundle(measured=measured(entry_count=100)))
        self.assertIn("grade-lut-entry-count", codes(plan))

    def test_parse_errors_block(self):
        plan = grade_lut.grade_lut_plan(bundle(
            measured=measured(parse_errors=["bad entry line"])))
        self.assertIn("grade-lut-parse-errors", codes(plan))

    def test_no_still_probe_blocks(self):
        plan = grade_lut.grade_lut_plan(
            bundle(measured=measured(samples=0)))
        self.assertIn("grade-lut-no-still-probe", codes(plan))
        self.assertFalse(plan["complete"])

    def test_fidelity_and_clipping_thresholds(self):
        plan = grade_lut.grade_lut_plan(bundle(measured=measured(
            mean_apply_error=0.02, max_apply_error=0.09,
            clipped_share=0.4)))
        self.assertIn("grade-lut-apply-error-high", codes(plan))
        self.assertIn("grade-lut-apply-peak-high", codes(plan))
        self.assertIn("grade-lut-clipping-high", codes(plan))

    def test_warning_pulls_readiness(self):
        hot = measured(recipe=dict(RECIPE, exposure_ev=0.05,
                                   contrast=1.04))
        plan = grade_lut.grade_lut_plan(bundle(measured=hot))
        self.assertEqual(plan["errors"], 0)
        self.assertGreaterEqual(plan["warnings"], 1)
        self.assertIn("grade-lut-clipping-warn", codes(plan))
        self.assertFalse(plan["grade_lut_ready"])

    def test_grey_nonmonotonic_and_rough_lattice_block(self):
        plan = grade_lut.grade_lut_plan(bundle(measured=measured(
            grey_worst_drop=0.05, max_step=0.3)))
        self.assertIn("grade-lut-grey-nonmonotonic", codes(plan))
        self.assertIn("grade-lut-lattice-rough", codes(plan))

    def test_missing_sha_and_failed_job_block(self):
        plan = grade_lut.grade_lut_plan(bundle(
            measured=measured(sha256="", status="failed")))
        self.assertIn("grade-lut-sha-missing", codes(plan))
        self.assertIn("grade-lut-output-failed", codes(plan))
        self.assertFalse(plan["complete"])

    def test_accepted_waiver_needs_code_and_reason(self):
        hot = measured(recipe=dict(RECIPE, exposure_ev=0.05,
                                   contrast=1.04))
        plan = grade_lut.grade_lut_plan(bundle(
            measured=hot,
            accepted=[{"code": "grade-lut-clipping-warn",
                       "reason": "إضاءات فجر مقصودة"}]))
        self.assertEqual(plan["warnings"], 0)
        self.assertEqual(plan["waived"],
                         ["grade-lut-clipping-warn"])
        # التحذير المُعفى ما زال يسحب التحقق والجاهزية:
        self.assertFalse(plan["grade_lut_verified"])
        self.assertFalse(plan["grade_lut_ready"])
        plan = grade_lut.grade_lut_plan(bundle(
            measured=hot,
            accepted=[{"code": "grade-lut-clipping-warn"},
                      {"code": "grade-lut-nope",
                       "reason": "سبب"}]))
        self.assertIn("grade-lut-accept-no-reason", codes(plan))
        self.assertIn("grade-lut-accept-unknown-code", codes(plan))

    def test_check_rederives_and_report_text(self):
        plan = grade_lut.grade_lut_plan(bundle())
        plan["findings"] = []  # لا تُوثق النتائج المدخلة
        report = grade_lut.grade_lut_report(plan)
        self.assertTrue(report["grade_lut_ready"])
        self.assertIn("SHIPS", report["text"])
        with self.assertRaises(ValueError):
            grade_lut.grade_lut_check({"kind": "other"})

    def test_coverage_six_guarantees(self):
        coverage = grade_lut.grade_lut_coverage()
        self.assertEqual(coverage["total"], 6)
        self.assertEqual(coverage["enforced"], 6)
        self.assertEqual(
            coverage["guarantees"],
            ["declared", "recipe", "lattice", "fidelity",
             "safety", "output"])


class HandlerTests(unittest.TestCase):
    def test_registered_in_core(self):
        self.assertIn("film.grade_lut", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 287)

    def test_handler_bake_mode_returns_cube(self):
        result = core.execute("film.grade_lut", {
            "film": {"name": "dua-reel-v3"},
            "source": {"look": "dawn-gold",
                       "still": "still_0042.png"},
            "recipe": RECIPE, "pixels": PIXELS,
            "title": "dawn-gold"})["result"]
        self.assertEqual(result["mode"], "bake")
        self.assertTrue(result["grade_lut_ready"])
        self.assertIn("LUT_3D_SIZE 33", result["cube"])
        self.assertEqual(result["facts"]["entry_count"], 33 ** 3)

    def test_handler_declared_mode_and_bad_payload(self):
        result = core.execute(
            "film.grade_lut", bundle())["result"]
        self.assertEqual(result["mode"], "declared")
        self.assertTrue(result["grade_lut_ready"])
        with self.assertRaises(ValueError):
            core.execute("film.grade_lut", {"recipe": RECIPE})


if __name__ == "__main__":
    unittest.main()
