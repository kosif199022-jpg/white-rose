"""اختبارات تدرج المشهد (white_rose.look_grade)."""
import unittest

from white_rose import look_grade as lg


class GradeKnobsTests(unittest.TestCase):
    def test_defaults_neutral(self):
        plan = lg.grade_knobs_plan()
        self.assertEqual(plan["knobs"]["exposure"], 0.0)
        self.assertEqual(plan["changed"], [])
        self.assertEqual(plan["steps"], ["knobs:float"])

    def test_out_of_range_rejected(self):
        with self.assertRaises(ValueError):
            lg.grade_knobs_plan({"exposure": 4.0})
        with self.assertRaises(ValueError):
            lg.grade_knobs_plan({"exposure": -3.5})
        with self.assertRaises(ValueError):
            lg.grade_knobs_plan({"contrast": -101})
        with self.assertRaises(ValueError):
            lg.grade_knobs_plan({"saturation": 100.5})

    def test_unknown_knob_rejected(self):
        with self.assertRaises(ValueError):
            lg.grade_knobs_plan({"glow": 10})

    def test_boundaries_accepted(self):
        plan = lg.grade_knobs_plan({"exposure": 3.0, "contrast": -100.0,
                                    "saturation": 100.0})
        self.assertEqual(plan["knobs"]["exposure"], 3.0)
        self.assertEqual(sorted(plan["changed"]),
                         ["contrast", "exposure", "saturation"])

    def test_log_profile_needs_lut(self):
        plan = lg.grade_knobs_plan(log_profile="d-log-m")
        self.assertIn("lut:built-in-d-log-m->rec709", plan["steps"])
        with self.assertRaises(ValueError):
            lg.grade_knobs_plan(log_profile="s-log3")
        plan = lg.grade_knobs_plan(log_profile="s-log3",
                                   lut="vendor.cube")
        self.assertIn("lut:vendor.cube->rec709", plan["steps"])


class GradePixelTests(unittest.TestCase):
    def test_exposure_doubles(self):
        knobs = {"exposure": 1.0}
        self.assertEqual(lg.grade_pixel([100, 100, 100], knobs),
                         [200, 200, 200])

    def test_neutral_is_identity(self):
        self.assertEqual(lg.grade_pixel([200, 100, 50], {}),
                         [200, 100, 50])

    def test_saturation_zero_is_grey(self):
        # luma = .2126*200 + .7152*100 + .0722*50 = 117.65 -> 118
        self.assertEqual(lg.grade_pixel([200, 100, 50],
                                        {"saturation": -100}),
                         [118, 118, 118])

    def test_clamped_to_255(self):
        self.assertEqual(lg.grade_pixel([200, 200, 200],
                                        {"exposure": 3.0}),
                         [255, 255, 255])


class ShadowTests(unittest.TestCase):
    def test_throw_east(self):
        plan = lg.shadow_throw_plan(45, 0, 100)
        self.assertEqual(plan["length_px"], 100.0)
        self.assertEqual(plan["dx_px"], 100.0)
        self.assertEqual(plan["dy_px"], 0.0)

    def test_throw_south(self):
        plan = lg.shadow_throw_plan(45, 90, 100)
        self.assertEqual(plan["dx_px"], 0.0)
        self.assertEqual(plan["dy_px"], 100.0)

    def test_overhead_no_shadow(self):
        plan = lg.shadow_throw_plan(90, 30, 100)
        self.assertEqual(plan["length_px"], 0.0)
        self.assertEqual(plan["dx_px"], 0.0)

    def test_low_sun_long_soft_shadow(self):
        plan = lg.shadow_throw_plan(8, 180, 100)
        self.assertGreater(plan["length_px"], 700.0)
        self.assertLess(plan["dx_px"], 0.0)
        self.assertGreater(plan["blur_radius"], 10.0)

    def test_invalid_rejected(self):
        with self.assertRaises(ValueError):
            lg.shadow_throw_plan(0, 0, 100)
        with self.assertRaises(ValueError):
            lg.shadow_throw_plan(91, 0, 100)
        with self.assertRaises(ValueError):
            lg.shadow_throw_plan(45, 360, 100)
        with self.assertRaises(ValueError):
            lg.shadow_throw_plan(45, 0, -5)
        with self.assertRaises(ValueError):
            lg.shadow_throw_plan(45, 0, 100, opacity=0)
        with self.assertRaises(ValueError):
            lg.shadow_throw_plan(45, 0, 100, softness_px=100)


class LutTests(unittest.TestCase):
    def test_plan_validates(self):
        plan = lg.lut_cube_plan(4, 0.7)
        self.assertEqual(plan["entries"], 64)
        self.assertEqual(plan["order"], "red-fastest")
        with self.assertRaises(ValueError):
            lg.lut_cube_plan(1)
        with self.assertRaises(ValueError):
            lg.lut_cube_plan(65)
        with self.assertRaises(ValueError):
            lg.lut_cube_plan(4, 1.5)

    def test_identity_lut_is_identity(self):
        table = lg.identity_lut(2)
        for px in ([0, 0, 0], [255, 255, 255], [128, 64, 32],
                   [10, 200, 90]):
            self.assertEqual(lg.apply_lut_pixel(px, table, 2, 1.0), px)

    def test_all_red_lut(self):
        table = [[1.0, 0.0, 0.0]] * 8
        self.assertEqual(lg.apply_lut_pixel([100, 150, 200], table, 2,
                                            1.0),
                         [255, 0, 0])

    def test_zero_intensity_is_identity(self):
        table = [[1.0, 0.0, 0.0]] * 8
        self.assertEqual(lg.apply_lut_pixel([100, 150, 200], table, 2,
                                            0.0),
                         [100, 150, 200])

    def test_half_intensity_blends(self):
        table = [[1.0, 0.0, 0.0]] * 8
        # r: .5*(200/255) + .5*1.0 = 0.892156... * 255 = 227.4999.. -> 227
        # (float arithmetic, not exact decimal 227.5)
        self.assertEqual(lg.apply_lut_pixel([200, 0, 0], table, 2, 0.5),
                         [227, 0, 0])

    def test_wrong_entry_count_rejected(self):
        with self.assertRaises(ValueError):
            lg.lut_from_entries([[0.0, 0.0, 0.0]] * 7, 2)
        with self.assertRaises(ValueError):
            lg.lut_from_entries([[2.0, 0.0, 0.0]] * 8, 2)


class PaletteTests(unittest.TestCase):
    def test_mood_palette(self):
        pal = lg.mood_palette("ليلة ممطرة دافئة", 5)
        self.assertEqual(pal["base"], "#c97b2d")
        self.assertEqual(pal["scheme"], "analogous")
        self.assertEqual(len(pal["colors"]), 5)
        self.assertEqual(pal["colors"][1], "#c97b2d")
        self.assertEqual(len(set(pal["colors"])), 5)
        for c in pal["colors"]:
            self.assertRegex(c, r"^#[0-9a-f]{6}$")

    def test_unknown_mood_rejected(self):
        with self.assertRaises(ValueError):
            lg.mood_palette("مزاج غير موجود")

    def test_count_range(self):
        with self.assertRaises(ValueError):
            lg.mood_palette("فجر هادئ", 1)
        with self.assertRaises(ValueError):
            lg.mood_palette("فجر هادئ", 9)
        self.assertEqual(len(lg.mood_palette("فجر هادئ", 2)["colors"]), 2)

    def test_text_color_contrast(self):
        self.assertEqual(lg.pick_text_color("#111111"), "#ffffff")
        self.assertEqual(lg.pick_text_color("#f5f0e0"), "#000000")


class StyleSpecTests(unittest.TestCase):
    def test_demo_spec_passes(self):
        spec = lg.demo_style_spec()
        check = lg.style_spec_check(spec)
        self.assertTrue(check["ok"], check["errors"])
        self.assertEqual(check["sections"], 9)
        self.assertEqual(check["hook_s"], 0.5)
        self.assertEqual(check["climax_s"], 5.0)
        self.assertEqual(check["end_frame_s"], 8.0)
        built = lg.build_style_spec(spec)
        self.assertEqual(built["frontmatter"]["id"], "warm-rainy-night")
        text = lg.style_spec_text(spec)
        self.assertIn("ليلة ممطرة دافئة", text)
        self.assertIn("## 8. Self-check", text)

    def test_missing_section_reported(self):
        spec = lg.demo_style_spec()
        del spec["donts"]
        check = lg.style_spec_check(spec)
        self.assertFalse(check["ok"])
        self.assertIn("missing section 'donts'", check["errors"])
        with self.assertRaises(ValueError):
            lg.build_style_spec(spec)

    def test_bad_timeline_reported(self):
        spec = lg.demo_style_spec()
        spec["timeline"]["hook_s"] = 2.0
        check = lg.style_spec_check(spec)
        self.assertFalse(check["ok"])
        self.assertTrue(any("hook_s" in e for e in check["errors"]))
        spec = lg.demo_style_spec()
        spec["timeline"]["end_frame_s"] = 7.0
        check = lg.style_spec_check(spec)
        self.assertFalse(check["ok"])

    def test_zone_outside_frame_reported(self):
        spec = lg.demo_style_spec()
        spec["layout"]["zones"][0]["x_pct"] = 90
        check = lg.style_spec_check(spec)
        self.assertFalse(check["ok"])
        self.assertTrue(any("right edge" in e for e in check["errors"]))

    def test_bad_palette_and_counts_reported(self):
        spec = lg.demo_style_spec()
        spec["palette"][0]["hex"] = "not-a-color"
        spec["donts"] = ["واحد فقط"]
        check = lg.style_spec_check(spec)
        self.assertFalse(check["ok"])
        self.assertTrue(any("palette[0].hex" in e for e in check["errors"]))
        self.assertTrue(any("donts needs" in e for e in check["errors"]))

    def test_vague_word_is_warning_only(self):
        spec = lg.demo_style_spec()
        spec["one_line"] = "مشهد جميل جدًا بلا قياس"
        check = lg.style_spec_check(spec)
        self.assertTrue(check["ok"])
        self.assertEqual(len(check["warnings"]), 1)


class LookGradePlanTests(unittest.TestCase):
    def test_full_plan(self):
        plan = lg.look_grade_plan(
            "ليلة ممطرة دافئة", mood="ليلة ممطرة دافئة",
            shadow={"elevation_deg": 25, "azimuth_deg": 200,
                    "height_px": 120},
            lut={"size": 4, "intensity": 0.7},
            style=lg.demo_style_spec())
        self.assertEqual(plan["capability"], "look.grade")
        self.assertEqual(plan["grade"]["knobs"]["temperature"], 18)
        self.assertGreater(plan["shadow"]["length_px"], 200.0)
        self.assertEqual(plan["lut"]["entries"], 64)
        self.assertEqual(plan["palette"]["count"], 5)
        self.assertEqual(plan["style"]["frontmatter"]["id"],
                         "warm-rainy-night")
        report = lg.look_grade_report(plan)
        self.assertTrue(report["ok"], report["findings"])
        self.assertIn("ليلة ممطرة دافئة", report["text"])

    def test_explicit_knobs_override_mood(self):
        plan = lg.look_grade_plan("اختبار", mood="فجر هادئ",
                                  knobs={"exposure": 0.5})
        self.assertEqual(plan["grade"]["knobs"]["exposure"], 0.5)
        self.assertEqual(plan["grade"]["knobs"]["temperature"], 0.0)

    def test_bad_knob_raises(self):
        with self.assertRaises(ValueError):
            lg.look_grade_plan("اختبار", knobs={"exposure": 9})

    def test_neutral_grade_warns(self):
        plan = lg.look_grade_plan("اختبار")
        check = lg.look_grade_check(plan)
        self.assertTrue(check["ok"])
        self.assertEqual(
            [f["code"] for f in check["findings"]], ["grade-neutral"])

    def test_handler(self):
        self.assertIn("look.grade", lg.HANDLERS)
        self.assertIn("look.grade", lg.INFO)
        report = lg.HANDLERS["look.grade"](
            {"scene": "ليلة ممطرة دافئة", "mood": "ليلة ممطرة دافئة"})
        self.assertTrue(report["ok"])
        self.assertEqual(report["scene"], "ليلة ممطرة دافئة")
        with self.assertRaises(ValueError):
            lg.HANDLERS["look.grade"]({"mood": "فجر هادئ"})


if __name__ == "__main__":
    unittest.main()
