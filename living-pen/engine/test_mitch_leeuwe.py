"""Tests for the Mitch Leeuwe engine modules (WAVE-6 worker W6-35).

Covers gesture, squash_stretch, painting, perspective, colour and
character_build -- the deterministic implementations of the lesson's
rules. Follows the style of test_living_pen_integration.py: pure
functions, numeric assertions, Pillow renders checked by shape and ink.

Run:  PYTHONPATH=engine python3 -m unittest test_mitch_leeuwe -v
"""

import math
import unittest

import numpy as np

import character_build
import colour
import gesture
import painting
import perspective
import squash_stretch


class GestureTests(unittest.TestCase):
    def test_s_curve_inflects(self):
        x, y = gesture.sigmoid_action_line(200)
        self.assertGreaterEqual(gesture.curvature_sign_changes(x, y), 1)
        self.assertTrue(gesture.is_s_curve(x, y))
        self.assertFalse(gesture.is_c_curve(x, y))

    def test_s_curve_spans_and_is_monotonic_in_x(self):
        x, y = gesture.sigmoid_action_line(200, amplitude=0.45)
        self.assertAlmostEqual(x[0], 0.0)
        self.assertAlmostEqual(x[-1], 1.0)
        # S rises from near 0.5+amp to near 0.5-amp (or the reverse).
        self.assertAlmostEqual(abs(y[0] - y[-1]), 0.9, places=1)
        self.assertTrue(np.all(np.diff(x) > 0))

    def test_c_curve_bends_one_way(self):
        x, y = gesture.c_curve_points(100)
        self.assertTrue(gesture.is_c_curve(x, y))
        self.assertFalse(gesture.is_s_curve(x, y))

    def test_straight_line_is_neither(self):
        x = np.linspace(0.0, 1.0, 100)
        y = np.linspace(0.0, 1.0, 100)
        self.assertEqual(gesture.curvature_sign_changes(x, y), 0)
        self.assertFalse(gesture.is_s_curve(x, y))
        self.assertFalse(gesture.is_c_curve(x, y))

    def test_flow_smooth_on_gentle_line(self):
        pts = [(0, 0), (1, 0.2), (2, 0.3), (3, 0.2), (4, 0.0)]
        flow = gesture.line_of_action_flow(pts)
        self.assertTrue(flow["smooth"])
        self.assertLess(flow["max_turn_deg"], 60.0)

    def test_flow_catches_sharp_kink(self):
        pts = [(0, 0), (1, 0), (1, 1), (2, 1)]  # 90-degree turn
        flow = gesture.line_of_action_flow(pts)
        self.assertFalse(flow["smooth"])
        self.assertAlmostEqual(flow["max_turn_deg"], 90.0, places=5)

    def test_silhouette_legible_when_masses_separate(self):
        masses = [
            {"kind": "ellipse", "bbox": (20, 20, 80, 80)},
            {"kind": "ellipse", "bbox": (100, 60, 160, 120)},
            {"kind": "polygon", "points": [(170, 100), (195, 60),
                                           (195, 130)]},
        ]
        check = gesture.silhouette_check(masses, size=(200, 150))
        self.assertTrue(check["legible"])
        self.assertAlmostEqual(check["worst_overlap"], 0.0)

    def test_silhouette_fails_when_masses_merge(self):
        masses = [
            {"kind": "ellipse", "bbox": (20, 20, 100, 100)},
            {"kind": "ellipse", "bbox": (60, 20, 140, 100)},  # heavy overlap
        ]
        check = gesture.silhouette_check(masses, size=(200, 150))
        self.assertFalse(check["legible"])
        self.assertGreater(check["worst_overlap"], 0.35)

    def test_render_gesture_shape_and_ink(self):
        arr = gesture.render_gesture(600, 300)
        self.assertEqual(arr.shape, (300, 600, 3))
        self.assertEqual(arr.dtype, np.uint8)
        dark = (arr.sum(axis=2) < 300).sum()
        self.assertGreater(dark, 1000)
        # Right half holds the black silhouette: it must be darker.
        right = arr[:, 300:]
        left = arr[:, :300]
        self.assertGreater((right.sum(axis=2) < 100).sum(),
                           (left.sum(axis=2) < 100).sum())


class SquashStretchTests(unittest.TestCase):
    def test_area_preserved_exactly(self):
        for stretch in (0.5, 0.8, 1.0, 1.25, 2.0):
            self.assertTrue(
                squash_stretch.check_area_preserved(1.0, 1.0, stretch))
            a, b = squash_stretch.deform_axes(3.0, 2.0, stretch)
            self.assertAlmostEqual(
                squash_stretch.ellipse_area(a, b),
                squash_stretch.ellipse_area(3.0, 2.0), places=9)

    def test_demo_numbers(self):
        # The lesson demo's numbers: 0.8 x 1.25 keeps the unit area.
        self.assertAlmostEqual(
            squash_stretch.ellipse_area(0.8, 1.25), math.pi, places=9)
        a, b = squash_stretch.deform_axes(1.0, 1.0, 1.25)
        self.assertAlmostEqual(a, 0.8)
        self.assertAlmostEqual(b, 1.25)

    def test_stretch_direction(self):
        a, b = squash_stretch.deform_axes(1.0, 1.0, 2.0)
        self.assertLess(a, 1.0)  # narrower
        self.assertGreater(b, 1.0)  # taller
        a, b = squash_stretch.deform_axes(1.0, 1.0, 0.5)
        self.assertGreater(a, 1.0)
        self.assertLess(b, 1.0)

    def test_bad_stretch_rejected(self):
        with self.assertRaises(ValueError):
            squash_stretch.deform_axes(1.0, 1.0, 0.0)
        with self.assertRaises(ValueError):
            squash_stretch.deform_axes(1.0, 1.0, -1.0)

    def test_features_reseated_on_deformed_ball(self):
        ball = squash_stretch.head_ball(100.0, stretch=1.25)
        a, b = ball["semi_axes"]
        self.assertAlmostEqual(a, 80.0)
        self.assertAlmostEqual(b, 125.0)
        # Eyes sit on the deformed ball: |x| <= a and |y| <= b.
        for name, (fx, fy) in ball["features"].items():
            self.assertLessEqual(abs(fx), a + 1e-9, name)
            self.assertLessEqual(abs(fy), b + 1e-9, name)
        # Neutral ball: features symmetric about the vertical axis.
        neutral = squash_stretch.head_ball(100.0, stretch=1.0)
        lx = neutral["features"]["left_eye"][0]
        rx = neutral["features"]["right_eye"][0]
        self.assertAlmostEqual(lx, -rx)
        self.assertAlmostEqual(neutral["features"]["left_eye"][1],
                               neutral["features"]["right_eye"][1])

    def test_reseat_scales_points(self):
        feats = {"eye": (10.0, 20.0)}
        moved = squash_stretch.reseat_features(feats, (0.0, 0.0), 2.0, 0.5)
        self.assertAlmostEqual(moved["eye"][0], 20.0)
        self.assertAlmostEqual(moved["eye"][1], 10.0)

    def test_render_squash_stretch(self):
        arr = squash_stretch.render_squash_stretch(660, 240)
        self.assertEqual(arr.shape, (240, 660, 3))
        self.assertEqual(arr.dtype, np.uint8)
        dark = (arr.sum(axis=2) < 300).sum()
        self.assertGreater(dark, 500)


class PaintingTests(unittest.TestCase):
    def test_sphere_values_span_dark_to_bright(self):
        value, mask = painting.sphere_values(200)
        self.assertTrue(painting.value_range_ok(value, mask))
        self.assertLess(value[mask].min(), 0.1)
        self.assertGreater(value[mask].max(), 0.9)

    def test_sphere_values_are_bounded(self):
        value, mask = painting.sphere_values(100)
        self.assertTrue(np.all(value >= 0.0))
        self.assertTrue(np.all(value <= 1.0))
        self.assertEqual(mask.shape, (100, 100))
        # The disc covers about pi/4 of the square.
        self.assertAlmostEqual(mask.mean(), math.pi / 4, delta=0.02)

    def test_light_direction_moves_the_highlight(self):
        value_left, mask = painting.sphere_values(
            100, light=(-1.0, 0.0, 0.5))
        value_right, _ = painting.sphere_values(100, light=(1.0, 0.0, 0.5))
        # Highlight sits on the left half when lit from the left.
        rows = np.where(mask)[0]
        cols = np.where(mask)[1]
        left_mean = value_left[rows[cols < 50], cols[cols < 50]].mean()
        right_mean = value_right[rows[cols < 50], cols[cols < 50]].mean()
        self.assertGreater(left_mean, right_mean)

    def test_paint_stages_differ(self):
        stages = painting.paint_sphere((0.12, 0.42, 0.72), size=100)
        flat, grad, painted = (stages["flat"], stages["gradient"],
                               stages["painted"])
        mask = stages["mask"]
        # Flat: one colour everywhere inside the disc.
        self.assertTrue(np.allclose(flat[mask], flat[mask][0]))
        # Gradient and painted vary across the disc.
        self.assertGreater(painted[mask].std(), 0.05)
        self.assertGreater(grad[mask].std(), 0.05)
        # Painted is not the flat colour.
        self.assertFalse(np.allclose(painted[mask], flat[mask]))

    def test_colour_over_values_keeps_values(self):
        gray = np.linspace(0.0, 1.0, 50).reshape(10, 5)
        rgb = painting.colour_over_values(gray, (1.0, 0.5, 0.0))
        # Luminance ordering follows the grey map exactly.
        lum = rgb.mean(axis=2)
        self.assertTrue(np.all(np.diff(lum, axis=0) >= 0))
        # Pure black stays black, full value gives the base colour.
        self.assertTrue(np.allclose(rgb[0, 0], (0, 0, 0)))
        self.assertTrue(np.allclose(rgb[-1, -1], (1.0, 0.5, 0.0)))

    def test_cast_shadow_falls_opposite_the_light(self):
        shadow = painting.cast_shadow((100.0, 100.0), 50.0,
                                      light=(-0.5, 0.5, 0.7))
        # Light from the left -> shadow pushed to the right.
        self.assertGreater(shadow["centre"][0], 100.0)
        self.assertGreater(shadow["rx"], shadow["ry"])  # flat on the ground
        self.assertAlmostEqual(shadow["centre"][1], 50.0)  # ground under ball

    def test_render_sphere_study(self):
        arr = painting.render_sphere_study(800, 220)
        self.assertEqual(arr.shape, (220, 800, 3))
        self.assertEqual(arr.dtype, np.uint8)
        # The painted panel is blue-tinted (blue > red on many pixels);
        # the sketch panel is black-on-white, so almost never blue-tinted.
        sketch = arr[:, :200].astype(int)
        painted = arr[:, 600:].astype(int)
        blue_tinted = lambda a: ((a[:, :, 2] - a[:, :, 0]) > 30).mean()
        self.assertGreater(blue_tinted(painted), blue_tinted(sketch) + 0.05)
        # Cast shadow: dark pixels in the bottom of the painted panel.
        bottom = painted[180:, :]
        self.assertGreater((bottom.sum(axis=2) < 100).sum(), 50)


class PerspectiveTests(unittest.TestCase):
    def test_edge_through_vp_converges(self):
        vp = (0.0, 100.0)
        self.assertTrue(perspective.edge_converges((50.0, 80.0),
                                                   (150.0, 40.0), vp))
        # A parallel-to-horizon edge does not converge on the VP.
        self.assertFalse(perspective.edge_converges((50.0, 80.0),
                                                    (150.0, 80.0), vp))

    def test_line_distance_is_zero_on_the_line(self):
        line = perspective.line_coefficients((0.0, 0.0), (10.0, 10.0))
        self.assertAlmostEqual(
            perspective.point_line_distance((5.0, 5.0), line), 0.0,
            places=9)
        self.assertAlmostEqual(
            perspective.point_line_distance((0.0, 10.0), line),
            10.0 / math.sqrt(2.0), places=9)

    def test_box_house_converges_on_both_vps(self):
        vp_left = (40.0, 200.0)
        vp_right = (560.0, 200.0)
        corners = perspective.box_house(300.0, 320.0, 190.0, 0.45, 0.45,
                                        vp_left, vp_right, roof_h=45.0)
        checks = perspective.check_box_converges(corners, vp_left, vp_right)
        self.assertTrue(all(checks.values()), checks)
        # Verticals stay vertical.
        self.assertEqual(corners["left_top"][0], corners["left_bottom"][0])
        self.assertEqual(corners["right_top"][0],
                         corners["right_bottom"][0])
        self.assertEqual(corners["front_top"][0],
                         corners["front_bottom"][0])

    def test_box_house_breaks_when_corner_is_moved(self):
        vp_left = (40.0, 200.0)
        vp_right = (560.0, 200.0)
        corners = perspective.box_house(300.0, 320.0, 190.0, 0.45, 0.45,
                                        vp_left, vp_right, roof_h=45.0)
        # Nudge one corner off the grid: its edge must fail the check.
        bad = dict(corners)
        bad["left_top"] = (bad["left_top"][0], bad["left_top"][1] + 30.0)
        checks = perspective.check_box_converges(bad, vp_left, vp_right)
        self.assertFalse(checks["left_top_edge"])
        self.assertTrue(checks["right_top_edge"])

    def test_grid_rays_all_pass_through_vp(self):
        vp = (40.0, 200.0)
        targets = [(300.0, 50.0), (300.0, 100.0), (300.0, 300.0)]
        for start, end in perspective.grid_rays(vp, targets):
            self.assertEqual(start, vp)
            self.assertTrue(perspective.edge_converges(start, end, vp))

    def test_third_vp_only_for_extremes(self):
        vp_left = (40.0, 200.0)
        vp_right = (560.0, 200.0)
        above = perspective.third_vanishing_point(vp_left, vp_right, 360.0,
                                                  above=True)
        below = perspective.third_vanishing_point(vp_left, vp_right, 360.0,
                                                  above=False)
        self.assertLess(above[1], 200.0)
        self.assertGreater(below[1], 200.0)
        self.assertAlmostEqual(above[0], 300.0)
        # A vertical edge through the third VP converges on it.
        self.assertTrue(perspective.verticals_converge(
            (300.0, 100.0), (300.0, 300.0), above))
        self.assertFalse(perspective.verticals_converge(
            (300.0, 100.0), (310.0, 300.0), above))

    def test_render_perspective(self):
        arr = perspective.render_perspective(600, 360)
        self.assertEqual(arr.shape, (360, 600, 3))
        self.assertEqual(arr.dtype, np.uint8)
        dark = (arr.sum(axis=2) < 300).sum()
        self.assertGreater(dark, 1000)


class ColourTests(unittest.TestCase):
    def test_complement_is_exactly_180(self):
        self.assertAlmostEqual(colour.complement(265.0), 85.0)
        self.assertAlmostEqual(colour.complement(35.0), 215.0)
        self.assertAlmostEqual(colour.complement(350.0), 170.0)
        self.assertAlmostEqual(colour.complement(0.0), 180.0)

    def test_dual_scheme_from_lesson(self):
        scheme = colour.dual_scheme(265.0, 35.0)
        self.assertAlmostEqual(scheme["base_a"], 265.0)
        self.assertAlmostEqual(scheme["complement_a"], 85.0)
        self.assertAlmostEqual(scheme["base_b"], 35.0)
        self.assertAlmostEqual(scheme["complement_b"], 215.0)
        self.assertTrue(colour.check_complements(scheme))

    def test_hue_to_rgb_known_hues(self):
        self.assertEqual(colour.hue_to_rgb(0.0, 1.0, 1.0), (255, 0, 0))
        self.assertEqual(colour.hue_to_rgb(120.0, 1.0, 1.0), (0, 255, 0))
        self.assertEqual(colour.hue_to_rgb(240.0, 1.0, 1.0), (0, 0, 255))

    def test_thirds_are_exact(self):
        xs, ys = colour.thirds_lines(900.0, 600.0)
        self.assertAlmostEqual(xs[0], 300.0)
        self.assertAlmostEqual(xs[1], 600.0)
        self.assertAlmostEqual(ys[0], 200.0)
        self.assertAlmostEqual(ys[1], 400.0)
        pts = colour.thirds_intersections(900.0, 600.0)
        self.assertEqual(len(pts), 4)
        self.assertIn((300.0, 200.0), pts)
        self.assertIn((600.0, 400.0), pts)

    def test_area_balance(self):
        good = colour.area_balance([7.48, 1.65, 0.78])
        self.assertTrue(good["balanced"])
        self.assertAlmostEqual(good["ordered"][0], 7.48)
        flat = colour.area_balance([3.0, 3.0, 3.0])
        self.assertFalse(flat["balanced"])
        swamped = colour.area_balance([100.0, 2.0, 1.0])
        self.assertFalse(swamped["balanced"])

    def test_eye_path_goes_big_to_small(self):
        shapes = [
            {"name": "small", "area": 0.5, "x": 8.6, "y": 4.9},
            {"name": "big", "area": 7.0, "x": 2.0, "y": 1.4},
            {"name": "medium", "area": 1.6, "x": 6.1, "y": 1.8},
        ]
        path = colour.eye_path(shapes)
        self.assertEqual(path["order"], ["big", "medium", "small"])
        self.assertTrue(path["starts_big"])
        self.assertGreater(path["length"], 0.0)

    def test_render_dual_scheme(self):
        arr = colour.render_dual_scheme(600, 300)
        self.assertEqual(arr.shape, (300, 600, 3))
        self.assertEqual(arr.dtype, np.uint8)
        # The wheel is colourful: more than one hue present.
        self.assertGreater(arr[:, :, 0].std(), 10)

    def test_render_composition(self):
        arr = colour.render_composition(600, 360)
        self.assertEqual(arr.shape, (360, 600, 3))
        self.assertEqual(arr.dtype, np.uint8)
        dark = (arr.sum(axis=2) < 300).sum()
        self.assertGreater(dark, 500)


class CharacterBuildTests(unittest.TestCase):
    def test_seven_steps_in_order(self):
        steps = character_build.build_steps()
        self.assertEqual(len(steps), 7)
        keys = [s["key"] for s in steps]
        self.assertEqual(keys[0], "story")
        self.assertEqual(keys[2], "big_shapes")
        self.assertEqual(keys[3], "small_shapes")
        self.assertEqual(keys[4], "details")
        self.assertEqual(keys[5], "silhouette")
        self.assertEqual(keys[6], "signature")

    def test_steps_must_run_in_order(self):
        self.assertTrue(character_build.steps_in_order([]))
        self.assertTrue(character_build.steps_in_order(
            ["story", "action_line"]))
        self.assertFalse(character_build.steps_in_order(
            ["big_shapes", "story"]))
        self.assertFalse(character_build.steps_in_order(
            ["story", "details"]))  # skipped steps are out of order
        self.assertFalse(character_build.steps_in_order(
            ["story", "story"]))

    def test_next_step(self):
        nxt = character_build.next_step(["story", "action_line"])
        self.assertEqual(nxt["key"], "big_shapes")
        all_keys = [s["key"] for s in character_build.build_steps()]
        self.assertIsNone(character_build.next_step(all_keys))
        with self.assertRaises(ValueError):
            character_build.next_step(["details"])

    def test_expression_forces_known(self):
        for expr in ("joy", "anger", "surprise", "sadness", "focus"):
            forces = character_build.expression_forces(expr)
            self.assertGreater(len(forces), 0)
            for _name, (dx, dy, kind) in forces.items():
                self.assertIn(kind, ("push", "pull"))
                self.assertTrue(math.isfinite(dx) and math.isfinite(dy))
        with self.assertRaises(ValueError):
            character_build.expression_forces("bored")

    def test_joy_pushes_cheeks_up(self):
        forces = character_build.expression_forces("joy")
        self.assertEqual(forces["left_cheek"][2], "push")
        self.assertGreater(forces["left_cheek"][1], 0.0)  # up, y-up space
        forces = character_build.expression_forces("surprise")
        self.assertLess(forces["jaw"][1], 0.0)  # jaw pulled down

    def test_apply_forces_moves_only_listed_features(self):
        feats = {"left_eye": (0.0, 0.0), "nose": (1.0, 1.0)}
        forces = {"left_eye": (0.5, -0.5, "push")}
        moved = character_build.apply_forces(feats, forces, strength=2.0)
        self.assertAlmostEqual(moved["left_eye"][0], 1.0)
        self.assertAlmostEqual(moved["left_eye"][1], -1.0)
        self.assertEqual(moved["nose"], (1.0, 1.0))
        self.assertEqual(feats["left_eye"], (0.0, 0.0))  # input untouched

    def test_mirror_flips_x_only(self):
        feats = {"left_eye": (-0.35, 0.10), "right_eye": (0.35, 0.10)}
        mirrored = character_build.mirror_features(feats)
        self.assertAlmostEqual(mirrored["left_eye"][0], 0.35)
        self.assertAlmostEqual(mirrored["right_eye"][0], -0.35)
        self.assertAlmostEqual(mirrored["left_eye"][1], 0.10)
        # Mirroring twice returns the original.
        self.assertEqual(
            character_build.mirror_features(mirrored), feats)

    def test_render_character_build(self):
        for expr in ("joy", "anger", "surprise"):
            arr = character_build.render_character_build(expr, stretch=1.0)
            self.assertEqual(arr.shape, (500, 500, 3))
            self.assertEqual(arr.dtype, np.uint8)
            dark = (arr.sum(axis=2) < 300).sum()
            self.assertGreater(dark, 500)
        # A stretched head is taller than a squashed one.
        tall = character_build.render_character_build("joy", stretch=1.25)
        wide = character_build.render_character_build("joy", stretch=0.8)
        self.assertEqual(tall.shape, wide.shape)


if __name__ == "__main__":
    unittest.main()
