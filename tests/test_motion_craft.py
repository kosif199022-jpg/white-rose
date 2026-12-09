"""اختبارات حرفة الحركة (white_rose.motion_craft)."""
import math
import unittest

from white_rose import core  # noqa: F401  (package loads)
from white_rose import motion_craft as mc


# ------------------------------------------------------------------ قوس

def arc_points():
    # خط أساس طوله 200 بكسل على قوس نصف قطره 100: مدى طبيعي 2.0
    # راديان — داخل القيد [1.8, 2.6] فلا تقليم.
    return [[0, 0], [25, 5], [50, 0], [75, -5], [100, 0],
            [125, 5], [150, 0], [175, -5], [200, 0]]


class ArcTests(unittest.TestCase):
    def test_arc_maps_points_onto_circle(self):
        plan = mc.arc_warp_plan(arc_points(), 100.0)
        self.assertEqual(plan["span_rad"], 2.0)
        self.assertFalse(plan["span_clamped"])
        for p in plan["points"]:
            dist = math.hypot(p["x"] - 0.0, p["y"] - 0.0)
            self.assertAlmostEqual(dist, 100.0 + p["offset_y"], places=4)
        angles = [p["angle_rad"] for p in plan["points"]]
        for a, b in zip(angles, angles[1:]):
            self.assertGreater(b, a)

    def test_arc_rotation_is_tangent(self):
        plan = mc.arc_warp_plan(arc_points(), 100.0)
        for p in plan["points"]:
            want = math.degrees(p["angle_rad"]) + 90.0
            self.assertAlmostEqual(p["rotation_deg"], want, places=4)

    def test_arc_span_clamped_to_range(self):
        short = [[0, 0], [50, 0], [100, 0]]
        plan = mc.arc_warp_plan(short, 100.0)
        self.assertEqual(plan["span_rad"], 1.8)
        self.assertTrue(plan["span_clamped"])
        long = [[0, 0], [150, 0], [300, 0]]
        plan = mc.arc_warp_plan(long, 100.0)
        self.assertEqual(plan["span_rad"], 2.6)
        self.assertTrue(plan["span_clamped"])

    def test_arc_check_clean(self):
        plan = mc.arc_warp_plan(arc_points(), 100.0)
        self.assertTrue(mc.arc_warp_check(plan)["ok"])

    def test_arc_check_flags_big_chord_sagitta(self):
        # مقطع واحد بطول 120 بكسل على نصف قطر 100: السهم ≈ 20 بكسل.
        plan = mc.arc_warp_plan([[0, 0], [120, 0]], 100.0)
        check = mc.arc_warp_check(plan)
        self.assertFalse(check["ok"])
        self.assertTrue(any(f["code"] == "arc-chord"
                            for f in check["findings"]))

    def test_arc_direction_reversed(self):
        plan = mc.arc_warp_plan(arc_points(), 100.0, direction=-1)
        angles = [p["angle_rad"] for p in plan["points"]]
        for a, b in zip(angles, angles[1:]):
            self.assertLess(b, a)
        self.assertTrue(mc.arc_warp_check(plan)["ok"])

    def test_arc_bad_inputs_rejected(self):
        with self.assertRaises(ValueError):
            mc.arc_warp_plan([[0, 0]], 100.0)
        with self.assertRaises(ValueError):
            mc.arc_warp_plan(arc_points(), 0)
        with self.assertRaises(ValueError):
            mc.arc_warp_plan([[50, 0], [0, 0]], 100.0)


# -------------------------------------------------------------- parallax

def parallax_layers():
    # كل طبقة تقطع عددًا صحيحًا من البلاطات في 4 ثوانٍ.
    return [
        {"name": "sky", "width": 1080, "parallax": 0.0, "speed": 0.0},
        {"name": "hills", "width": 540, "parallax": 0.25, "speed": 135.0},
        {"name": "trees", "width": 360, "parallax": 0.5, "speed": 90.0},
        {"name": "bushes", "width": 270, "parallax": 0.9, "speed": 135.0},
    ]


class ParallaxTests(unittest.TestCase):
    def test_parallax_layers_close_cleanly(self):
        plan = mc.parallax_plan(parallax_layers(), 4.0)
        self.assertTrue(mc.parallax_check(plan)["ok"])
        self.assertEqual([l["tiles_exact"] for l in plan["layers"]],
                         [0.0, 1.0, 1.0, 2.0])

    def test_parallax_open_layer_reports_fix_speeds(self):
        layers = [{"name": "hills", "width": 540, "parallax": 0.25,
                   "speed": 67.5}]
        plan = mc.parallax_plan(layers, 4.0)
        check = mc.parallax_check(plan)
        self.assertFalse(check["ok"])
        self.assertTrue(any(f["code"] == "parallax-open"
                            for f in check["findings"]))
        self.assertEqual(plan["layers"][0]["fix_speeds"], (0.0, 135.0))

    def test_parallax_layers_move_at_different_rates(self):
        plan = mc.parallax_plan(parallax_layers(), 4.0,
                                camera_speed_px_s=60.0)
        frame = mc.parallax_frame(plan, 120.0)
        offsets = {l["name"]: l["xs"][0] for l in frame["layers"]}
        self.assertEqual(offsets["sky"], -1080.0)  # ثابتة: تبدأ ببلاطة قبلها
        self.assertNotEqual(offsets["hills"], offsets["bushes"])
        # الطبقة الأقرب (parallax أكبر) تتحرك أكثر مع الكاميرا.
        self.assertLess(offsets["bushes"], offsets["hills"])

    def test_parallax_tiles_cover_viewport(self):
        plan = mc.parallax_plan(parallax_layers(), 4.0)
        frame = mc.parallax_frame(plan, 333.0)
        for layer, spec in zip(frame["layers"], plan["layers"]):
            self.assertLessEqual(min(layer["xs"]), 0)
            self.assertGreaterEqual(max(layer["xs"]) + spec["width"],
                                    plan["viewport_w"])

    def test_parallax_bad_layer_rejected(self):
        with self.assertRaises(ValueError):
            mc.parallax_plan([{"name": "x", "width": 0,
                               "parallax": 1.0, "speed": 10}], 4.0)
        with self.assertRaises(ValueError):
            mc.parallax_plan(parallax_layers(), 0)


# ------------------------------------------------------------------- cel

class CelTests(unittest.TestCase):
    def test_cel_loop_closes_when_cels_divide_frames(self):
        plan = mc.cel_loop_plan(48, [{"name": "walker", "cels": 8},
                                     {"name": "bird", "cels": 6},
                                     {"name": "flag", "cels": 4}])
        self.assertTrue(mc.cel_loop_check(plan)["ok"])

    def test_cel_loop_open_reports_fix_lengths(self):
        plan = mc.cel_loop_plan(50, [{"name": "walker", "cels": 8}])
        check = mc.cel_loop_check(plan)
        self.assertFalse(check["ok"])
        self.assertTrue(any(f["code"] == "cel-open"
                            for f in check["findings"]))
        self.assertEqual(plan["actors"][0]["fix_loop_frames"], (48, 56))

    def test_cel_frame_repeats_without_jump(self):
        plan = mc.cel_loop_plan(48, [{"name": "walker", "cels": 8}])
        first = mc.cel_loop_frame(plan, 0)["cels"]
        last = mc.cel_loop_frame(plan, 48)["cels"]
        self.assertEqual(first, last)
        seen = [mc.cel_loop_frame(plan, f)["cels"]["walker"]
                for f in range(48)]
        self.assertEqual(sorted(set(seen)), list(range(8)))
        # 8 خلايا × 6 إطارات لكل خلية = 48 إطارًا.
        self.assertEqual(seen[:6], [0] * 6)
        self.assertEqual(seen[6:12], [1] * 6)

    def test_cel_frame_index_in_range(self):
        plan = mc.cel_loop_plan(48, [{"name": "walker", "cels": 8},
                                     {"name": "bird", "cels": 6}])
        for f in range(0, 200, 7):
            frame = mc.cel_loop_frame(plan, f)["cels"]
            self.assertTrue(0 <= frame["walker"] < 8)
            self.assertTrue(0 <= frame["bird"] < 6)


# --------------------------------------------------------------- إيماءة

def gesture_masses():
    return [
        {"kind": "ellipse", "bbox": [85, 10, 115, 40]},    # رأس
        {"kind": "ellipse", "bbox": [70, 45, 130, 110]},   # جسم
        {"kind": "polygon",
         "points": [[80, 110], [95, 110], [100, 145], [75, 145]]},  # رجل
    ]


class GestureTests(unittest.TestCase):
    def test_silhouette_legible_masses(self):
        result = mc.silhouette_check(gesture_masses())
        self.assertTrue(result["legible"])
        self.assertEqual(result["components"], 3)
        self.assertLessEqual(result["worst_overlap"], 0.35)

    def test_silhouette_overlap_detected(self):
        masses = [
            {"kind": "ellipse", "bbox": [70, 40, 130, 110]},
            {"kind": "ellipse", "bbox": [80, 50, 140, 120]},
        ]
        result = mc.silhouette_check(masses)
        self.assertFalse(result["legible"])
        self.assertGreater(result["worst_overlap"], 0.35)
        plan = mc.gesture_plan(masses)
        check = mc.gesture_check(plan)
        self.assertFalse(check["ok"])
        self.assertTrue(any(f["code"] == "silhouette-overlap"
                            for f in check["findings"]))

    def test_silhouette_tiny_mass_detected(self):
        masses = gesture_masses() + [
            {"kind": "ellipse", "bbox": [150, 10, 154, 14]}]
        result = mc.silhouette_check(masses)
        self.assertFalse(result["legible"])
        plan = mc.gesture_plan(masses)
        self.assertTrue(any(f["code"] == "silhouette-tiny-mass"
                            for f in mc.gesture_check(plan)["findings"]))

    def test_gesture_flow_smooth(self):
        skeleton = [[100, 20], [95, 50], [105, 80], [98, 110],
                    [102, 140]]
        flow = mc.gesture_flow_check(skeleton)
        self.assertTrue(flow["smooth"])
        self.assertLess(flow["max_turn_deg"], 60.0)

    def test_gesture_flow_sharp_turn_flagged(self):
        skeleton = [[0, 0], [50, 0], [50, 50], [0, 50], [0, 0]]
        flow = mc.gesture_flow_check(skeleton)
        self.assertFalse(flow["smooth"])
        self.assertAlmostEqual(flow["max_turn_deg"], 90.0, places=4)
        plan = mc.gesture_plan(gesture_masses(), skeleton)
        self.assertTrue(any(f["code"] == "gesture-flow-sharp"
                            for f in mc.gesture_check(plan)["findings"]))

    def test_gesture_curve_s_shape(self):
        pts = [[t, 0.5 - 0.45 * math.tanh(6.0 * (t - 0.5))]
               for t in [i / 20.0 for i in range(21)]]
        flow = mc.gesture_flow_check(pts)
        self.assertEqual(flow["curve"], "s")
        self.assertGreaterEqual(flow["curvature_sign_changes"], 1)

    def test_gesture_curve_c_shape(self):
        pts = [[100 + 40 * math.cos(a), 100 + 40 * math.sin(a)]
               for a in [math.radians(d) for d in range(-60, 61, 10)]]
        flow = mc.gesture_flow_check(pts)
        self.assertEqual(flow["curve"], "c")
        self.assertEqual(flow["curvature_sign_changes"], 0)


# --------------------------------------------------------- ضغط / تمدد

class SquashTests(unittest.TestCase):
    def test_squash_preserves_area(self):
        for stretch in (0.5, 0.8, 1.0, 1.25, 2.0):
            w, h = mc.squash_stretch_axes(120.0, 180.0, stretch)
            self.assertAlmostEqual(w * h, 120.0 * 180.0, places=6)

    def test_squash_tall_narrow_and_wide_short(self):
        w, h = mc.squash_stretch_axes(120.0, 180.0, 1.25)
        self.assertLess(w, 120.0)
        self.assertGreater(h, 180.0)
        w, h = mc.squash_stretch_axes(120.0, 180.0, 0.8)
        self.assertGreater(w, 120.0)
        self.assertLess(h, 180.0)

    def test_squash_frame_area_preserved(self):
        plan = mc.squash_stretch_plan(
            120.0, 180.0,
            [{"t": 0.0, "stretch": 1.0}, {"t": 0.4, "stretch": 1.15},
             {"t": 0.8, "stretch": 0.85}, {"t": 1.2, "stretch": 1.0}],
            fps=30, duration_s=1.2)
        self.assertTrue(mc.squash_stretch_check(plan)["ok"])
        for i in range(0, 37):
            frame = mc.squash_stretch_frame(plan, i / 30.0)
            self.assertAlmostEqual(frame["area"], 21600.0, delta=0.001)

    def test_squash_bad_steps_rejected(self):
        with self.assertRaises(ValueError):
            mc.squash_stretch_plan(120.0, 180.0,
                                   [{"t": 0.0, "stretch": 0.0}])
        with self.assertRaises(ValueError):
            mc.squash_stretch_plan(
                120.0, 180.0,
                [{"t": 0.5, "stretch": 1.0}, {"t": 0.2, "stretch": 1.1}])


# ------------------------------------------------- خطة موحدة + المعالج

def scene_spec():
    return {
        "fps": 30,
        "duration_s": 4.0,
        "arc": {"points": arc_points(), "radius_px": 100.0},
        "parallax": {"layers": parallax_layers(), "loop_s": 4.0,
                     "camera_speed_px_s": 60.0},
        "cel": {"loop_frames": 48,
                "actors": [{"name": "walker", "cels": 8},
                           {"name": "bird", "cels": 6}]},
        "gesture": {"masses": gesture_masses(),
                    "skeleton": [[100, 20], [95, 50], [105, 80],
                                 [98, 110], [102, 140]]},
        "squash": {"width": 120.0, "height": 180.0,
                   "steps": [{"t": 0.0, "stretch": 1.0},
                             {"t": 0.4, "stretch": 1.15},
                             {"t": 0.8, "stretch": 0.85},
                             {"t": 1.2, "stretch": 1.0}],
                   "duration_s": 1.2},
    }


class SceneTests(unittest.TestCase):
    def test_scene_plan_and_check_ok(self):
        plan = mc.motion_craft_plan(scene_spec())
        self.assertEqual(plan["duration_s"], 4.0)
        self.assertEqual(sorted(plan["sections"]),
                         ["arc", "cel", "gesture", "parallax", "squash"])
        self.assertTrue(mc.motion_craft_check(plan)["ok"])

    def test_scene_frame_is_deterministic(self):
        plan = mc.motion_craft_plan(scene_spec())
        first = mc.motion_craft_frame(plan, 1.0)
        second = mc.motion_craft_frame(plan, 1.0)
        self.assertEqual(first, second)
        self.assertEqual(first["cel"]["cels"]["walker"], 5)
        self.assertAlmostEqual(first["squash"]["area"], 21600.0, delta=0.001)

    def test_scene_report_text(self):
        report = mc.motion_craft_report(mc.motion_craft_plan(scene_spec()))
        self.assertTrue(report["ok"])
        self.assertEqual(report["capability"], "motion.craft")
        self.assertIn("تُسلَّم", report["text"])

    def test_handler_scene(self):
        report = mc.HANDLERS["motion.craft"](
            {"kind": "scene", "track": scene_spec()})
        self.assertTrue(report["ok"])

    def test_handler_single_kind(self):
        report = mc.HANDLERS["motion.craft"](
            {"kind": "cel",
             "track": {"loop_frames": 48,
                       "actors": [{"name": "walker", "cels": 8}]}})
        self.assertTrue(report["ok"])
        self.assertEqual(report["sections"], ["cel"])

    def test_handler_unknown_kind_rejected(self):
        with self.assertRaises(ValueError):
            mc.HANDLERS["motion.craft"](
                {"kind": "teleport", "track": {}})

    def test_handler_bare_spec(self):
        report = mc.HANDLERS["motion.craft"](scene_spec())
        self.assertTrue(report["ok"])

    def test_info_names_capability(self):
        self.assertIn("motion.craft", mc.INFO)
        self.assertIn("motion.craft", mc.HANDLERS)


if __name__ == "__main__":
    unittest.main()
