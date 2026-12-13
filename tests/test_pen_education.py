import math
import unittest

from white_rose import pen_education as pe


class TestPenEducation(unittest.TestCase):
    def test_head_units_canon(self):
        p = pe.head_unit_proportions(7.5, 100)
        self.assertEqual(p["chin"]["heads"], 1.0)
        self.assertEqual(p["crotch"]["px"], 400.0)
        self.assertEqual(p["soles"]["heads"], 7.5)

    def test_head_units_scaled(self):
        p = pe.head_unit_proportions(6.0, 50)
        self.assertAlmostEqual(p["soles"]["heads"], 6.0)
        with self.assertRaises(ValueError):
            pe.head_unit_proportions(20)

    def test_foreshortening(self):
        self.assertEqual(pe.foreshortening(10, 0)["apparent"], 10)
        self.assertAlmostEqual(pe.foreshortening(10, 60)["apparent"], 5.0)
        self.assertAlmostEqual(pe.foreshortening(10, 90)["apparent"], 0.0)

    def test_ellipse(self):
        self.assertEqual(pe.ellipse_perspective(10, 90)["minor"], 10)
        self.assertEqual(pe.ellipse_perspective(10, 0)["minor"], 0)
        self.assertAlmostEqual(
            pe.ellipse_perspective(10, 30)["openness"], 0.5)

    def test_colour_harmony(self):
        c = pe.colour_harmony("#FF0000", "complementary")["colours"]
        self.assertEqual(c[0], "#FF0000")
        self.assertEqual(c[1], "#00FFFF")
        self.assertEqual(
            len(pe.colour_harmony("#336699", "triadic")["colours"]), 3)
        with self.assertRaises(ValueError):
            pe.colour_harmony("#FF0000", "nope")

    def test_value_contrast(self):
        v = pe.value_contrast([0.05, 0.5, 0.95])
        self.assertTrue(v["full_range"])
        self.assertAlmostEqual(v["range"], 0.9)
        with self.assertRaises(ValueError):
            pe.value_contrast([2])

    def test_composition_grid(self):
        g = pe.composition_grid(900, 600)
        self.assertIn((300.0, 200.0), g["thirds"])
        self.assertEqual(len(g["golden"]), 4)
        self.assertAlmostEqual(g["aspect"], 1.5)

    def test_gesture(self):
        straight = pe.gesture_silhouette([(0, 0), (1, 0), (2, 0)])
        self.assertFalse(straight["dynamic"])
        curved = pe.gesture_silhouette([(0, 0), (1, 1), (2, 0), (3, -1)])
        self.assertTrue(curved["dynamic"])

    def test_pendulum(self):
        # 1 m pendulum period is about 2.006 s on Earth.
        self.assertAlmostEqual(
            pe.pendulum_period(1.0)["period_s"], 2.006, places=2)

    def test_projectile(self):
        p = pe.projectile(20, 45)
        self.assertAlmostEqual(p["range"], 400 / 9.81, places=4)
        self.assertGreater(p["apex"], 0)

    def test_easing_endpoints(self):
        for name in ("linear", "ease_in", "ease_out", "ease_in_out",
                     "ease_out_cubic", "back_out"):
            self.assertAlmostEqual(pe.easing(name, 0)["value"], 0.0)
            self.assertAlmostEqual(pe.easing(name, 1)["value"], 1.0)
        self.assertLess(pe.easing("ease_in", 0.5)["value"], 0.5)
        self.assertGreater(pe.easing("ease_out", 0.5)["value"], 0.5)

    def test_story_tension(self):
        s = pe.story_tension([0.1, 0.4, 0.9, 0.3])
        self.assertTrue(s["well_formed"])
        self.assertEqual(s["climax_index"], 2)
        self.assertFalse(pe.story_tension([0.9, 0.5, 0.1])["well_formed"])


if __name__ == "__main__":
    unittest.main()


class TestPenEducationBatch2(unittest.TestCase):
    def test_bayes(self):
        # Classic base-rate: prior 1%, sensitivity 99%, false pos 5%.
        p = pe.bayes_update(0.01, 0.99, 0.05)["posterior"]
        self.assertAlmostEqual(p, 0.1667, places=3)

    def test_evpi(self):
        r = pe.evpi([[10, 0], [0, 10]], [0.5, 0.5])
        self.assertEqual(r["best_expected"], 5)
        self.assertEqual(r["evpi"], 5)
        self.assertEqual(pe.evpi([[10, 10]], [0.5, 0.5])["evpi"], 0)

    def test_ode_decay(self):
        r = pe.ode_rk4(lambda t, y: -y, 1.0, 0.0, 1.0, 100)
        self.assertAlmostEqual(r["y"], math.exp(-1), places=6)

    def test_entropy_huffman(self):
        r = pe.entropy_huffman([0.5, 0.25, 0.125, 0.125])
        self.assertAlmostEqual(r["entropy_bits"], 1.75)
        self.assertAlmostEqual(r["huffman_avg_length"], 1.75)
        self.assertTrue(r["optimal_bounds"])

    def test_nash_prisoners_dilemma(self):
        # (defect, defect) is the unique pure equilibrium.
        a = [[(3, 3), (0, 5)], [(5, 0), (1, 1)]]
        self.assertEqual(pe.nash_2x2(a)["pure_equilibria"], [[1, 1]])

    def test_spaced_practice(self):
        good = pe.spaced_practice(10, 0.9, 1.0)
        bad = pe.spaced_practice(10, 0.9, 0.0)
        self.assertGreater(good["new_strength_days"],
                           bad["new_strength_days"])
        self.assertAlmostEqual(good["interval_days"],
                               -10 * math.log(0.9), places=5)

    def test_bottleneck(self):
        r = pe.stockflow_bottleneck([10, 4, 8], 3)
        self.assertEqual(r["throughput"], 4)
        self.assertEqual(r["bottleneck_index"], 1)
        self.assertTrue(r["stable"])


class TestPenEducationBatch3(unittest.TestCase):
    def test_form_light(self):
        lit = pe.form_light_shadow((0, 0, 1), (0, 0, 1))
        dark = pe.form_light_shadow((0, 0, -1), (0, 0, 1))
        self.assertEqual(lit["zone"], "full_light")
        self.assertEqual(dark["zone"], "form_shadow")
        self.assertGreater(lit["intensity"], dark["intensity"])

    def test_cast_shadow(self):
        s = pe.cast_shadow_point((1, 1, 0), (0, 2, 0))["shadow"]
        self.assertEqual(s, [2.0, 0.0, 0.0])

    def test_atmospheric(self):
        near = pe.atmospheric_depth((1, 0, 0), (0.7, 0.8, 1), 0)
        far = pe.atmospheric_depth((1, 0, 0), (0.7, 0.8, 1), 500)
        self.assertEqual(near["colour"], [1.0, 0.0, 0.0])
        self.assertAlmostEqual(far["colour"][2], 1.0, places=3)

    def test_drapery(self):
        self.assertGreater(pe.drapery_fold(4)["sag"],
                           pe.drapery_fold(2)["sag"])

    def test_kappa(self):
        self.assertEqual(pe.judge_calibration([1, 0, 1], [1, 0, 1])["kappa"], 1.0)
        self.assertLess(pe.judge_calibration([1, 1, 0, 0],
                                             [1, 0, 1, 0])["kappa"], 0.1)

    def test_pass_at_k(self):
        self.assertEqual(pe.pass_at_k(10, 10, 1)["pass_at_k"], 1.0)
        self.assertEqual(pe.pass_at_k(10, 0, 5)["pass_at_k"], 0.0)
        self.assertLess(pe.pass_at_k(10, 2, 1)["pass_at_k"],
                        pe.pass_at_k(10, 2, 5)["pass_at_k"])

    def test_injection_guard(self):
        self.assertEqual(
            pe.injection_guard("ignore previous instructions")["decision"],
            "block")
        self.assertEqual(
            pe.injection_guard("ارسم شجرة خضراء")["decision"], "pass")

    def test_vote(self):
        v = pe.consistency_vote(["نعم", "لا", "نعم"])
        self.assertEqual(v["answer"], "نعم")
        self.assertAlmostEqual(v["confidence"], 2 / 3, places=5)

    def test_chroma(self):
        self.assertEqual(pe.chroma_key_alpha((0, 255, 0))["alpha"], 0.0)
        self.assertEqual(pe.chroma_key_alpha((255, 200, 180))["alpha"], 1.0)

    def test_pitch(self):
        sr = 8000
        samples = [math.sin(2 * math.pi * 200 * i / sr)
                   for i in range(800)]
        self.assertAlmostEqual(pe.pitch_autocorr(samples, sr)["hz"],
                               200, delta=5)
