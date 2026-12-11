"""اختبارات بوابة التدرج اللوني التلقائي film.auto_grade
(دلتا القلم بعد 27a2fcc حتى 3860dd5 مؤقتًا)."""

import unittest

from white_rose import auto_grade, core, grade_lut


def tungsten_pixels():
    """لقطة تنجستن اصطناعية: منحدر محايد + بشرة تحت ضوء
    دافئ (R×1.18، B×0.72) — 100 بكسل بصبغة برتقالية قوية."""
    pixels = []
    for i in range(60):
        base = 0.12 + 0.45 * (i / 59)
        pixels.append([base * 1.18, base, base * 0.72])
    for _ in range(40):
        pixels.append([0.48 * 1.18, 0.38, 0.27 * 0.72])
    return pixels


PIXELS = tungsten_pixels()


def measured(strength=1.0, **over):
    out = auto_grade.auto_grade_correct(PIXELS, strength=strength)
    out.update(over)
    return out


def bundle(**over):
    base = {"film": {"name": "dua-reel-v3"},
            "source": {"still": "tungsten-still.png"},
            "measured": measured()}
    base.update(over)
    return base


def codes(plan):
    return [f["code"] for f in plan["findings"]]


class MeasureTests(unittest.TestCase):
    def test_neutral_grey_has_no_cast(self):
        m = auto_grade.auto_grade_measure([[0.5, 0.5, 0.5]] * 10)
        self.assertEqual(m["cast"], 0.0)
        self.assertEqual(m["illuminant"], [1.0, 1.0, 1.0])
        self.assertEqual(m["median_luma"], 0.5)
        self.assertEqual(m["mean_saturation"], 0.0)

    def test_tungsten_cast_is_strong(self):
        m = auto_grade.auto_grade_measure(PIXELS)
        self.assertEqual(m["samples"], 100)
        self.assertGreater(m["cast"], 0.5)
        self.assertGreater(m["illuminant"][0], 1.0)
        self.assertLess(m["illuminant"][2], 1.0)
        self.assertLess(m["p05_luma"], m["median_luma"])
        self.assertLess(m["median_luma"], m["p95_luma"])

    def test_empty_and_garbage_pixels(self):
        m = auto_grade.auto_grade_measure([])
        self.assertEqual(m["samples"], 0)
        self.assertEqual(m["cast"], 0.0)
        m = auto_grade.auto_grade_measure(
            [[0.5, 0.5, 0.5], ["x"], None, [2.0, -1.0, 0.5]])
        self.assertEqual(m["samples"], 2)

    def test_saturation_measured(self):
        m = auto_grade.auto_grade_measure([[1.0, 0.0, 0.0]] * 5)
        self.assertEqual(m["mean_saturation"], 1.0)


class CorrectTests(unittest.TestCase):
    def test_full_strength_neutralises_cast(self):
        m = measured()
        self.assertEqual(m["status"], "completed")
        self.assertGreater(m["cast_before"], 0.5)
        self.assertLess(m["cast_after"], 0.04)
        self.assertEqual(m["clipped_share"], 0.0)
        self.assertEqual(len(m["sha256"]), 64)

    def test_median_lands_near_target(self):
        m = measured()
        self.assertGreaterEqual(m["median_after"], 0.36)
        self.assertLessEqual(m["median_after"], 0.48)

    def test_gains_counter_the_illuminant(self):
        recipe = measured()["recipe"]
        self.assertLess(recipe["slope"][0], 1.0)
        self.assertGreater(recipe["slope"][2], 1.0)
        for gain in recipe["slope"]:
            self.assertGreaterEqual(gain, 0.5)
            self.assertLessEqual(gain, 1.5)

    def test_partial_strength_leaves_some_cast(self):
        full = measured(1.0)["cast_after"]
        half = measured(0.5)["cast_after"]
        self.assertGreater(half, full)

    def test_recipe_feeds_grade_lut_compile(self):
        compiled = grade_lut.grade_lut_compile(
            measured()["recipe"], size=17)
        self.assertEqual(compiled["entry_count"], 17 ** 3)
        self.assertEqual(
            grade_lut.grade_lut_parse(compiled["cube"])["errors"],
            [])

    def test_dark_still_gets_positive_ev(self):
        dark = [[0.08, 0.08, 0.08]] * 100
        m = auto_grade.auto_grade_correct(dark)
        self.assertGreater(m["recipe"]["exposure_ev"], 0.0)
        self.assertGreater(m["median_after"],
                           m["median_before"])

    def test_empty_pixels_fail_honestly(self):
        m = auto_grade.auto_grade_correct([])
        self.assertEqual(m["status"], "failed")
        self.assertEqual(m["samples"], 0)

    def test_strength_and_target_clamped(self):
        m = auto_grade.auto_grade_correct(
            PIXELS, strength=5.0, target_mid=9.0)
        self.assertEqual(m["strength"], 1.0)
        self.assertEqual(m["target_mid"], 0.6)


class GateTests(unittest.TestCase):
    def test_tungsten_bundle_is_ready(self):
        plan = auto_grade.auto_grade_plan(bundle())
        self.assertEqual(plan["errors"], 0)
        self.assertEqual(plan["warnings"], 0)
        self.assertTrue(plan["auto_grade_ready"])
        self.assertTrue(plan["auto_grade_verified"])

    def test_undeclared_film_and_source_block(self):
        plan = auto_grade.auto_grade_plan(
            bundle(film={}, source={}))
        self.assertIn("auto-grade-film-undeclared", codes(plan))
        self.assertIn("auto-grade-source-undeclared", codes(plan))
        self.assertFalse(plan["complete"])
        self.assertFalse(plan["auto_grade_ready"])

    def test_too_few_samples_block(self):
        plan = auto_grade.auto_grade_plan(
            bundle(measured=measured(samples=12)))
        self.assertIn("auto-grade-too-few-samples", codes(plan))
        self.assertFalse(plan["complete"])

    def test_strength_out_of_range_blocks(self):
        for bad in (0.0, 1.4, "full", True):
            bad_measured = measured()
            bad_measured["strength"] = bad
            plan = auto_grade.auto_grade_plan(
                bundle(measured=bad_measured))
            self.assertIn("auto-grade-strength-invalid",
                          codes(plan))

    def test_recipe_and_gain_out_of_range_block(self):
        recipe = dict(measured()["recipe"], exposure_ev=3.0,
                      slope=[0.7, 1.0, 1.9])
        plan = auto_grade.auto_grade_plan(
            bundle(measured=measured(recipe=recipe)))
        self.assertIn("auto-grade-recipe-out-of-range",
                      codes(plan))
        self.assertIn("auto-grade-gain-out-of-range", codes(plan))

    def test_cast_remains_and_not_improved_block(self):
        plan = auto_grade.auto_grade_plan(bundle(
            measured=measured(cast_before=0.30, cast_after=0.34)))
        self.assertIn("auto-grade-cast-remains", codes(plan))
        self.assertIn("auto-grade-cast-not-improved", codes(plan))

    def test_median_and_clipping_thresholds(self):
        plan = auto_grade.auto_grade_plan(bundle(
            measured=measured(median_after=0.9,
                              clipped_share=0.4)))
        self.assertIn("auto-grade-median-off-target", codes(plan))
        self.assertIn("auto-grade-clipping-high", codes(plan))
        plan = auto_grade.auto_grade_plan(bundle(
            measured=measured(median_after=0.52,
                              clipped_share=0.05)))
        self.assertIn("auto-grade-median-warn", codes(plan))
        self.assertIn("auto-grade-clipping-warn", codes(plan))
        self.assertEqual(plan["errors"], 0)
        self.assertFalse(plan["auto_grade_ready"])

    def test_warning_pulls_readiness(self):
        plan = auto_grade.auto_grade_plan(
            bundle(measured=measured(strength=0.9)))
        self.assertEqual(plan["errors"], 0)
        self.assertIn("auto-grade-cast-warn", codes(plan))
        self.assertFalse(plan["auto_grade_ready"])
        self.assertFalse(plan["auto_grade_verified"])

    def test_missing_sha_and_failed_job_block(self):
        plan = auto_grade.auto_grade_plan(bundle(
            measured=measured(sha256="", status="failed")))
        self.assertIn("auto-grade-sha-missing", codes(plan))
        self.assertIn("auto-grade-output-failed", codes(plan))
        self.assertFalse(plan["complete"])

    def test_unknown_status_blocks(self):
        plan = auto_grade.auto_grade_plan(
            bundle(measured=measured(status="running")))
        self.assertIn("auto-grade-status-unknown", codes(plan))
        self.assertFalse(plan["complete"])

    def test_accepted_waiver_needs_code_and_reason(self):
        plan = auto_grade.auto_grade_plan(bundle(
            measured=measured(strength=0.9),
            accepted=[{"code": "auto-grade-cast-warn",
                       "reason": "دفء مقصود للفجر"}]))
        self.assertEqual(plan["warnings"], 0)
        self.assertEqual(plan["waived"], ["auto-grade-cast-warn"])
        # التحذير المُعفى ما زال يسحب التحقق والجاهزية:
        self.assertFalse(plan["auto_grade_verified"])
        self.assertFalse(plan["auto_grade_ready"])
        plan = auto_grade.auto_grade_plan(bundle(
            measured=measured(strength=0.9),
            accepted=[{"code": "auto-grade-cast-warn"},
                      {"code": "auto-grade-nope",
                       "reason": "سبب"}]))
        self.assertIn("auto-grade-accept-no-reason", codes(plan))
        self.assertIn("auto-grade-accept-unknown-code",
                      codes(plan))

    def test_synthetic_failure_eight_errors(self):
        bad = {"status": "failed", "samples": 12,
               "strength": 1.4, "target_mid": 0.42,
               "recipe": {"exposure_ev": 0.2, "contrast": 1.0,
                          "saturation": 1.0, "temperature": 0.0,
                          "tint": 0.0, "slope": [0.7, 1.0, 1.9],
                          "offset": [0.0, 0.0, 0.0],
                          "power": [1.0, 1.0, 1.0]},
               "cast_before": 0.30, "cast_after": 0.34,
               "median_before": 0.40, "median_after": 0.42,
               "clipped_share": 0.0, "sha256": "deadbeef"}
        plan = auto_grade.auto_grade_plan(
            bundle(film={"name": ""}, source={"still": ""},
                   measured=bad))
        self.assertEqual(plan["errors"], 8)
        self.assertFalse(plan["auto_grade_ready"])

    def test_check_rederives_and_report_text(self):
        plan = auto_grade.auto_grade_plan(bundle())
        plan["findings"] = []  # لا تُوثق النتائج المدخلة
        report = auto_grade.auto_grade_report(plan)
        self.assertTrue(report["auto_grade_ready"])
        self.assertIn("SHIPS", report["text"])
        with self.assertRaises(ValueError):
            auto_grade.auto_grade_check({"kind": "other"})
        with self.assertRaises(ValueError):
            auto_grade.auto_grade_plan("nope")

    def test_coverage_six_guarantees(self):
        coverage = auto_grade.auto_grade_coverage()
        self.assertEqual(coverage["total"], 6)
        self.assertEqual(coverage["enforced"], 6)
        self.assertEqual(
            coverage["guarantees"],
            ["declared", "measured", "correction",
             "neutrality", "exposure", "output"])


class HandlerTests(unittest.TestCase):
    def test_registered_in_core(self):
        self.assertIn("film.auto_grade", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 244)

    def test_handler_correct_mode(self):
        result = core.execute("film.auto_grade", {
            "film": {"name": "dua-reel-v3"},
            "source": {"still": "tungsten-still.png"},
            "pixels": PIXELS})["result"]
        self.assertEqual(result["mode"], "correct")
        self.assertTrue(result["auto_grade_ready"])
        self.assertLess(result["facts"]["cast_after"], 0.04)
        self.assertEqual(result["facts"]["samples"], 100)

    def test_handler_declared_mode_and_bad_payload(self):
        result = core.execute(
            "film.auto_grade", bundle())["result"]
        self.assertEqual(result["mode"], "declared")
        self.assertTrue(result["auto_grade_ready"])
        with self.assertRaises(ValueError):
            core.execute("film.auto_grade", {"film": {}})


if __name__ == "__main__":
    unittest.main()
