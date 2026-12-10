"""اختبارات حرفة الرسم (white_rose.drawing_craft) — 7 قدرات."""
import math
import unittest

from white_rose import drawing_craft as dc


class AnatomyTests(unittest.TestCase):
    def test_thirds_and_eye_line(self):
        plan = dc.anatomy_plan(head_height=300)
        lm = plan["landmarks"]
        self.assertEqual(lm["brow_y"], 100.0)
        self.assertEqual(lm["eye_line_y"], 150.0)
        self.assertEqual(lm["nose_base_y"], 200.0)
        self.assertEqual(lm["chin_y"], 300.0)

    def test_five_eye_widths(self):
        plan = dc.anatomy_plan(head_height=300, head_width=250)
        lm = plan["landmarks"]
        self.assertEqual(lm["eye_width"], 50.0)
        self.assertEqual(lm["left_eye"]["centre"][0], 75.0)
        self.assertEqual(lm["right_eye"]["centre"][0], 175.0)
        self.assertEqual(lm["nose"]["x1"] - lm["nose"]["x0"], 50.0)

    def test_figure_eight_heads(self):
        plan = dc.anatomy_plan(head_height=100, body_height=800)
        stations = plan["figure"]["stations"]
        self.assertEqual(plan["figure"]["head_unit"], 100.0)
        self.assertEqual(stations["navel"], 300.0)
        self.assertEqual(stations["crotch"], 400.0)
        self.assertEqual(stations["feet"], 800.0)
        self.assertTrue(dc.anatomy_report(plan)["ok"])

    def test_face_triangle_equilateral_passes(self):
        side = 100.0
        face = {"eye_left": [0, 0], "eye_right": [side, 0],
                "lip_base": [side / 2, side * math.sqrt(3) / 2]}
        report = dc.anatomy_report(dc.anatomy_plan(face=face))
        self.assertLess(report["face_triangle"]["relative_deviation"],
                        0.01)
        self.assertEqual(report["warnings"], 0)

    def test_face_triangle_skew_warns(self):
        face = {"eye_left": [0, 0], "eye_right": [100, 0],
                "lip_base": [50, 30]}
        report = dc.anatomy_report(dc.anatomy_plan(face=face))
        self.assertTrue(any(f["code"] == "face-triangle"
                            for f in report["findings"]))

    def test_invalid_and_handler(self):
        with self.assertRaises(ValueError):
            dc.anatomy_plan(head_height=0)
        report = dc.HANDLERS["visual.anatomy"]({"head_height": 240})
        self.assertEqual(report["capability"], "visual.anatomy")
        self.assertIn("التشريح", report["text"])


class PerspectiveTests(unittest.TestCase):
    def test_box_edges_converge(self):
        report = dc.perspective_report(dc.perspective_plan())
        self.assertTrue(report["ok"], report["findings"])
        for edge in report["box_edges"]:
            self.assertLess(edge["vp_miss"], 0.01)

    def test_corners_on_rays(self):
        plan = dc.perspective_plan(
            width=1000, height=500, horizon_y=200,
            vp_left=[-200, 200], vp_right=[1200, 200],
            box={"front_x": 500, "top_y": 100, "bottom_y": 400,
                 "left_frac": 0.5, "right_frac": 0.25})
        corners = plan["box_corners"]
        self.assertEqual(corners["left_top"], [150.0, 150.0])
        self.assertEqual(corners["right_bottom"], [675.0, 350.0])
        self.assertEqual(plan["horizon_line"], [[0.0, 200.0],
                                                [1000.0, 200.0]])

    def test_bad_edge_fails_check(self):
        plan = dc.perspective_plan(edges=[
            {"name": "crooked", "from": [400, 100], "to": [100, 90],
             "vp": "left"}])
        report = dc.perspective_report(plan)
        self.assertFalse(report["ok"])
        self.assertTrue(any(f["code"] == "edge-misses-vp"
                            for f in report["findings"]))

    def test_vp_off_horizon_fails(self):
        report = dc.perspective_report(dc.perspective_plan(
            horizon_y=200, vp_left=[-100, 260], vp_right=[1100, 200]))
        self.assertTrue(any(f["code"] == "vp-off-horizon"
                            for f in report["findings"]))

    def test_grid_rays_from_both_vps(self):
        plan = dc.perspective_plan(grid_targets=[[0, 540], [960, 540]])
        self.assertEqual(len(plan["grid_rays"]), 4)
        self.assertEqual({r["vp"] for r in plan["grid_rays"]},
                         {"left", "right"})

    def test_invalid_and_handler(self):
        with self.assertRaises(ValueError):
            dc.perspective_plan(box={"left_frac": 1.5})
        report = dc.HANDLERS["visual.perspective"]({})
        self.assertTrue(report["ok"])


class ColourSchemeTests(unittest.TestCase):
    def test_dual_complements_180(self):
        plan = dc.colour_scheme_plan(base_hue=265, hue_b=35)
        hues = {c["role"]: c["hue"] for c in plan["colours"]}
        self.assertEqual(hues["complement-a"], 85.0)
        self.assertEqual(hues["complement-b"], 215.0)
        self.assertTrue(dc.colour_scheme_report(plan)["ok"])

    def test_rgb_and_hex_consistent(self):
        plan = dc.colour_scheme_plan(base_hue=0, scheme="complementary",
                                     saturation=1.0, value=1.0)
        base, comp = plan["colours"]
        self.assertEqual(base["rgb"], [255, 0, 0])
        self.assertEqual(base["hex"], "#ff0000")
        self.assertEqual(comp["rgb"], [0, 255, 255])

    def test_area_shares_sum_and_order(self):
        plan = dc.colour_scheme_plan(base_hue=200, scheme="triadic")
        shares = [c["area_share"] for c in plan["colours"]]
        self.assertAlmostEqual(sum(shares), 1.0, places=3)
        self.assertEqual(shares, sorted(shares, reverse=True))
        self.assertGreater(shares[0], 0.5)

    def test_base_hex_and_thirds(self):
        plan = dc.colour_scheme_plan(base="#ff0000", scheme="analogous",
                                     width=900, height=600)
        self.assertAlmostEqual(plan["base_hue"], 0.0, places=1)
        self.assertIn([300.0, 200.0],
                      plan["thirds"]["intersections"])

    def test_eye_path_largest_first(self):
        plan = dc.colour_scheme_plan(base_hue=120, shapes=[
            {"name": "small", "at": [10, 10], "area": 5},
            {"name": "big", "at": [50, 50], "area": 90},
            {"name": "mid", "at": [30, 30], "area": 40}])
        self.assertEqual([s["name"] for s in plan["eye_path"]],
                         ["big", "mid", "small"])

    def test_invalid_and_handler(self):
        with self.assertRaises(ValueError):
            dc.colour_scheme_plan(base_hue=10, scheme="rainbow")
        with self.assertRaises(ValueError):
            dc.colour_scheme_plan()
        report = dc.HANDLERS["look.colour_scheme"]({"base_hue": 40})
        self.assertEqual(len(report["colours"]), 4)


class HandwritingTests(unittest.TestCase):
    STROKE = {"points": [[0, 50], [40, 10], [80, 50], [120, 20]]}

    def test_timeline_from_length(self):
        plan = dc.handwriting_plan(strokes=[self.STROKE, self.STROKE],
                                   speed_px_s=100, gap_s=0.1)
        first, second = plan["strokes"]
        self.assertAlmostEqual(first["duration_s"],
                               first["length_px"] / 100, places=3)
        self.assertAlmostEqual(second["start_s"],
                               first["end_s"] + 0.1, places=3)
        self.assertTrue(dc.handwriting_report(plan)["ok"])

    def test_pressure_controls_width(self):
        heavy = {"points": [[0, 0, 1.0], [50, 0, 1.0], [100, 0, 1.0]]}
        light = {"points": [[0, 20, 0.0], [50, 20, 0.0],
                            [100, 20, 0.0]]}
        plan = dc.handwriting_plan(strokes=[heavy, light],
                                   min_width=2, max_width=8)
        self.assertGreater(max(plan["strokes"][0]["widths"]),
                           max(plan["strokes"][1]["widths"]) + 3)
        for stroke in plan["strokes"]:
            self.assertLess(stroke["widths"][0],
                            max(stroke["widths"]))  # taper

    def test_frame_is_pure_in_t(self):
        plan = dc.handwriting_plan(strokes=[self.STROKE])
        end = plan["duration_s"]
        self.assertEqual(dc.handwriting_frame(plan, 0)["strokes"][0]
                         ["points"], [])
        half = dc.handwriting_frame(plan, end / 2)["strokes"][0]
        self.assertAlmostEqual(half["progress"], 0.5, places=2)
        self.assertLess(len(half["points"]),
                        len(plan["strokes"][0]["points"]))
        full = dc.handwriting_frame(plan, end + 5)["strokes"][0]
        self.assertEqual(full["progress"], 1.0)

    def test_bitmap_skeleton_strokes(self):
        bitmap = ["....##...."] * 4 + ["##########"] * 2 \
            + ["....##...."] * 4
        plan = dc.handwriting_plan(bitmap=bitmap, step_px=1.0)
        self.assertGreaterEqual(len(plan["strokes"]), 2)
        self.assertTrue(dc.handwriting_report(plan)["ok"])
        for stroke in plan["strokes"]:
            self.assertTrue(all(w > 0 for w in stroke["widths"]))

    def test_derived_pressure_in_range(self):
        plan = dc.handwriting_plan(strokes=[self.STROKE])
        pressures = plan["strokes"][0]["pressures"]
        self.assertTrue(all(0.2 <= p <= 1.0 for p in pressures))

    def test_invalid_and_handler(self):
        with self.assertRaises(ValueError):
            dc.handwriting_plan()
        with self.assertRaises(ValueError):
            dc.handwriting_plan(bitmap=["...", "..."])
        report = dc.HANDLERS["visual.handwriting"](
            {"strokes": [self.STROKE]})
        self.assertTrue(report["ok"])


class WhiteboardDoodleTests(unittest.TestCase):
    OPS = [{"op": "doodle", "id": "house", "kind": "house",
            "at": [100, 100], "w": 200, "h": 200},
           {"op": "write", "id": "label", "text": "بيت",
            "at": [150, 340],
            "anchor": {"target": "house", "point": [200, 200]}},
           {"op": "line", "id": "ground", "from": [50, 320],
            "to": [400, 320]}]

    def test_ops_timed_in_order(self):
        plan = dc.whiteboard_doodle_plan(self.OPS)
        starts = [op["start_s"] for op in plan["ops"]]
        self.assertEqual(starts, sorted(starts))
        self.assertAlmostEqual(plan["duration_s"],
                               plan["ops"][-1]["end_s"], places=3)
        self.assertTrue(dc.whiteboard_doodle_report(plan)["ok"])

    def test_doodle_shapes_have_geometry(self):
        for kind in dc.DOODLE_KINDS:
            plan = dc.whiteboard_doodle_plan(
                [{"op": "doodle", "kind": kind, "at": [10, 10],
                  "w": 100, "h": 100}])
            op = plan["ops"][0]
            self.assertGreater(op["length_px"], 50, kind)
            self.assertGreaterEqual(op["bbox"][0], 0, kind)
            self.assertLessEqual(op["bbox"][2], 160, kind)

    def test_frame_partial_and_write_chars(self):
        plan = dc.whiteboard_doodle_plan(self.OPS)
        frame = dc.whiteboard_doodle_frame(plan, plan["duration_s"] / 2)
        self.assertTrue(any(0 < op["progress"] < 1
                            for op in frame["ops"]))
        done = dc.whiteboard_doodle_frame(plan, plan["duration_s"] + 1)
        label = [op for op in done["ops"] if op["id"] == "label"][0]
        self.assertEqual(label["visible_chars"], 3)

    def test_anchor_far_and_erase_unknown_fail(self):
        plan = dc.whiteboard_doodle_plan([
            {"op": "rect", "id": "box", "at": [0, 0], "w": 50, "h": 50},
            {"op": "write", "text": "x", "at": [500, 500],
             "anchor": {"target": "box", "point": [500, 500]}},
            {"op": "erase", "target": "ghost"}])
        report = dc.whiteboard_doodle_report(plan)
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("anchor-far", codes)
        self.assertIn("erase-unknown", codes)
        self.assertFalse(report["ok"])

    def test_erase_known_and_out_of_board(self):
        plan = dc.whiteboard_doodle_plan([
            {"op": "ellipse", "id": "ball", "at": [1590, 100],
             "rx": 40, "ry": 40},
            {"op": "erase", "target": "ball"}])
        report = dc.whiteboard_doodle_report(plan)
        self.assertTrue(any(f["code"] == "out-of-board"
                            for f in report["findings"]))
        self.assertEqual(plan["ops"][1]["bbox"],
                         plan["ops"][0]["bbox"])

    def test_invalid_and_handler(self):
        with self.assertRaises(ValueError):
            dc.whiteboard_doodle_plan([{"op": "doodle", "kind": "ufo",
                                        "at": [0, 0]}])
        with self.assertRaises(ValueError):
            dc.whiteboard_doodle_plan([
                {"op": "line", "id": "a", "from": [0, 0], "to": [1, 1]},
                {"op": "line", "id": "a", "from": [0, 0], "to": [2, 2]}])
        report = dc.HANDLERS["visual.whiteboard_doodle"](
            {"ops": self.OPS})
        self.assertTrue(report["ok"])


class CharacterBuildTests(unittest.TestCase):
    def test_seven_steps_and_next(self):
        plan = dc.character_build_plan(done=["story", "action_line"])
        self.assertEqual(len(plan["steps"]), 7)
        self.assertEqual(plan["next_step"], "big_shapes")
        self.assertTrue(plan["in_order"])
        full = dc.character_build_plan(
            done=[key for key, _ in dc.BUILD_STEPS], prop="مفتاح")
        self.assertIsNone(full["next_step"])
        self.assertTrue(dc.character_build_report(full)["ok"])

    def test_out_of_order_fails(self):
        report = dc.character_build_report(
            dc.character_build_plan(done=["details", "story"]))
        self.assertFalse(report["ok"])
        self.assertTrue(any(f["code"] == "steps-out-of-order"
                            for f in report["findings"]))

    def test_expression_forces_move_features(self):
        plan = dc.character_build_plan(expression="joy")
        before, after = plan["features_before"], plan["features_after"]
        self.assertGreater(after["mouth_left"][1],
                           before["mouth_left"][1])
        self.assertLess(after["mouth_left"][0], before["mouth_left"][0])
        still = dc.character_build_plan(expression="joy", strength=0)
        self.assertEqual(still["features_after"],
                         still["features_before"])

    def test_mirror_asymmetry_warns(self):
        features = {"left_eye": [-0.6, 0.1], "right_eye": [0.2, 0.1]}
        report = dc.character_build_report(dc.character_build_plan(
            features=features, strength=0))
        self.assertTrue(any(f["code"] == "mirror-asymmetry"
                            for f in report["findings"]))

    def test_silhouette_overlap_warns(self):
        shapes = [{"name": "head", "bbox": [0, 0, 100, 100]},
                  {"name": "torso", "bbox": [10, 10, 110, 110]}]
        report = dc.character_build_report(
            dc.character_build_plan(shapes=shapes))
        self.assertGreater(report["silhouette_overlaps"][0]["iou"], 0.35)
        self.assertTrue(any(f["code"] == "silhouette-overlap"
                            for f in report["findings"]))

    def test_signature_needs_prop_and_handler(self):
        done = [key for key, _ in dc.BUILD_STEPS]
        report = dc.character_build_report(
            dc.character_build_plan(done=done))
        self.assertTrue(any(f["code"] == "signature-no-prop"
                            for f in report["findings"]))
        with self.assertRaises(ValueError):
            dc.character_build_plan(expression="bored")
        handled = dc.HANDLERS["direct.character_build"]({})
        self.assertEqual(handled["next_step"], "story")


class PaletteLabTests(unittest.TestCase):
    def test_extract_median_cut(self):
        pixels = (["#7a1f2b"] * 40 + ["#f5e6c8"] * 40
                  + ["#224466"] * 20)
        plan = dc.palette_lab_plan(pixels=pixels, count=3)
        hexes = {c["hex"] for c in plan["extracted"]}
        self.assertEqual(hexes, {"#7a1f2b", "#f5e6c8", "#224466"})
        self.assertAlmostEqual(
            sum(c["share"] for c in plan["extracted"]), 1.0, places=2)

    def test_harmony_from_base(self):
        plan = dc.palette_lab_plan(base="#7a1f2b", scheme="triadic",
                                   count=5)
        self.assertEqual(len(plan["harmony"]), 5)
        self.assertEqual(plan["harmony"][0]["role"], "base")

    def test_wcag_contrast_extremes(self):
        self.assertAlmostEqual(
            dc.contrast_ratio([0, 0, 0], [255, 255, 255]), 21.0,
            places=1)
        self.assertAlmostEqual(
            dc.contrast_ratio([128, 128, 128], [128, 128, 128]), 1.0)
        plan = dc.palette_lab_plan(pixels=["#000000", "#ffffff"],
                                   count=2)
        pair = plan["contrast_matrix"][0]
        self.assertTrue(pair["aaa_normal"])

    def test_text_choice_readable(self):
        plan = dc.palette_lab_plan(base="#224466", count=3)
        for choice in plan["text_choices"]:
            self.assertGreaterEqual(choice["ratio"], 3.0)
            self.assertIn(choice["text"],
                          ("#111111", "#ffffff", "#f5f5f0", "#ffe9c4"))

    def test_value_study_sphere(self):
        plan = dc.palette_lab_plan(base="#3366aa")
        study = plan["value_study"]
        self.assertGreater(study["samples"], 40)
        self.assertLess(study["min"], 0.1)
        self.assertGreater(study["max"], 0.9)
        ramp = study["ramp"]
        self.assertLess(sum(ramp[0]["rgb"]), sum(ramp[-1]["rgb"]))

    def test_invalid_and_handler(self):
        with self.assertRaises(ValueError):
            dc.palette_lab_plan()
        with self.assertRaises(ValueError):
            dc.palette_lab_plan(base="not-a-colour")
        report = dc.HANDLERS["look.palette_lab"]({"base": "#7a1f2b"})
        self.assertTrue(report["ok"], report["findings"])


class RegistryTests(unittest.TestCase):
    def test_handlers_and_info_match(self):
        expected = {"visual.anatomy", "visual.perspective",
                    "look.colour_scheme", "visual.handwriting",
                    "visual.whiteboard_doodle", "direct.character_build",
                    "look.palette_lab"}
        self.assertEqual(set(dc.HANDLERS), expected)
        self.assertEqual(set(dc.INFO), expected)
        for purpose, inputs in dc.INFO.values():
            self.assertTrue(purpose and inputs)


if __name__ == "__main__":
    unittest.main()
