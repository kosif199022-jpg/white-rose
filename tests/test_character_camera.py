"""اختبارات الشخصية + الكاميرا (white_rose.character_camera)."""
import unittest

from white_rose import character_camera as cc


def base_camera():
    return {"moves": [
        {"kind": "pan", "start_frame": 0, "end_frame": 59,
         "from": {"dx": 0.0, "dy": 0.0}, "to": {"dx": 0.2, "dy": 0.0}},
        {"kind": "dolly", "start_frame": 60, "end_frame": 89,
         "from": {"scale": 1.0}, "to": {"scale": 1.12}},
    ]}


def plan(character="girl", camera=None, frames=90, **kwargs):
    return cc.character_camera_plan(character, camera or base_camera(),
                                    frames, **kwargs)


class DrawOrderTests(unittest.TestCase):
    def test_girl_back_body_face_order(self):
        order = plan()["parts"]["draw_order"]
        self.assertLess(order.index("back_braid"), order.index("body"))
        self.assertLess(order.index("body"), order.index("head"))
        self.assertLess(order.index("head"), order.index("face"))
        self.assertEqual(order[0], "back_braid")
        self.assertEqual(order[-1], "front_braid")

    def test_boy_order_scarf_and_glasses(self):
        order = plan("boy")["parts"]["draw_order"]
        self.assertLess(order.index("coat"), order.index("scarf"))
        self.assertLess(order.index("scarf"), order.index("head"))
        self.assertLess(order.index("head"), order.index("glasses"))
        self.assertLess(order.index("glasses"), order.index("face"))
        self.assertEqual(order[0], "back_hair")
        self.assertEqual(order[-1], "front_hair")

    def test_only_two_characters_allowed(self):
        for bad in ("dragon", "cat", "mina", ""):
            with self.assertRaises(ValueError):
                plan(bad)

    def test_unknown_part_rejected(self):
        with self.assertRaises(ValueError):
            plan(parts={"body": {}, "wings": {}})

    def test_anchor_pixels_match_canvas(self):
        rows = {r["part"]: r
                for r in plan()["parts"]["parts"]}
        self.assertEqual(rows["head"]["anchor_px"], (540.0, 422.4))


class MissingPartTests(unittest.TestCase):
    def test_missing_face_is_reported(self):
        parts = {name: {} for name in
                 ("back_braid", "coat_back", "body", "boots", "coat",
                  "head", "front_braid")}
        p = plan(parts=parts)
        self.assertIn("face", p["missing"])
        self.assertIn("face", p["required_missing"])
        self.assertFalse(p["ok"])

    def test_missing_part_is_check_error(self):
        parts = {name: {} for name in
                 ("back_braid", "coat_back", "body", "boots", "coat",
                  "head", "front_braid")}
        check = cc.character_camera_check(plan(parts=parts))
        self.assertFalse(check["ok"])
        self.assertTrue(any(f["code"] == "missing-part"
                            for f in check["findings"]))

    def test_complete_plan_ships(self):
        check = cc.character_camera_check(plan())
        self.assertTrue(check["ok"])
        self.assertEqual(check["errors"], 0)


class CameraFrameTests(unittest.TestCase):
    def test_pan_deterministic_and_increasing(self):
        p = plan()
        values = [cc.character_camera_frame(p, f)["offset_x_px"]
                  for f in (0, 15, 30, 45, 59)]
        self.assertEqual(values[0], 0.0)
        self.assertTrue(all(b > a for a, b in zip(values, values[1:])))
        self.assertEqual(cc.character_camera_frame(p, 30),
                         cc.character_camera_frame(p, 30))
        self.assertEqual(values[-1], 216.0)

    def test_tilt_moves_vertically_only(self):
        p = cc.character_camera_plan(
            "girl", {"moves": [{"kind": "tilt", "start_frame": 0,
                                "end_frame": 29,
                                "from": {"dy": 0.0},
                                "to": {"dy": 0.1}}]}, 30)
        first = cc.character_camera_frame(p, 0)
        last = cc.character_camera_frame(p, 29)
        self.assertEqual(first["offset_x_px"], 0.0)
        self.assertEqual(last["offset_x_px"], 0.0)
        self.assertEqual(last["offset_y_px"], 192.0)
        self.assertGreater(last["offset_y_px"], first["offset_y_px"])

    def test_zoom_scales_about_focus(self):
        p = cc.character_camera_plan(
            "boy", {"moves": [{"kind": "zoom", "start_frame": 0,
                               "end_frame": 29, "focus": (0.5, 0.3),
                               "from": {"scale": 1.0},
                               "to": {"scale": 1.12}}]}, 30)
        mid = cc.character_camera_frame(p, 15)
        self.assertEqual((mid["focus_x"], mid["focus_y"]), (0.5, 0.3))
        self.assertGreater(mid["scale"], 1.0)
        self.assertLess(mid["scale"], 1.12)
        self.assertEqual(cc.character_camera_frame(p, 29)["scale"], 1.12)

    def test_dolly_near_parts_shift_more(self):
        p = plan()
        frame = cc.character_camera_frame(p, 89)
        shifts = {s["part"]: s["shift_px"]
                  for s in frame["layer_shifts"]}
        self.assertGreater(shifts["front_braid"], shifts["back_braid"])
        self.assertGreater(shifts["front_braid"], 0.0)
        self.assertEqual(frame["scale"], 1.12)

    def test_frame_out_of_range_rejected(self):
        p = plan()
        with self.assertRaises(ValueError):
            cc.character_camera_frame(p, 90)
        with self.assertRaises(ValueError):
            cc.character_camera_frame(p, -1)

    def test_overlapping_moves_rejected(self):
        with self.assertRaises(ValueError):
            cc.character_camera_plan("girl", {"moves": [
                {"kind": "pan", "start_frame": 0, "end_frame": 30,
                 "from": {"dx": 0.0, "dy": 0.0},
                 "to": {"dx": 0.1, "dy": 0.0}},
                {"kind": "tilt", "start_frame": 20, "end_frame": 40,
                 "from": {"dy": 0.0}, "to": {"dy": 0.1}}]}, 60)

    def test_unknown_move_kind_rejected(self):
        with self.assertRaises(ValueError):
            cc.character_camera_plan("girl", {"moves": [
                {"kind": "crane", "start_frame": 0, "end_frame": 10,
                 "from": {}, "to": {}}]}, 30)

    def test_long_static_is_warning_only(self):
        p = cc.character_camera_plan(
            "girl", {"moves": [{"kind": "static", "start_frame": 0,
                                "end_frame": 89}]}, 90)
        check = cc.character_camera_check(p)
        self.assertTrue(check["ok"])
        self.assertTrue(any(f["code"] == "static-hold-long"
                            for f in check["findings"]))


class EditableSceneTests(unittest.TestCase):
    def scene(self):
        return {"frames": 90, "fps": 30,
                "layers": [
                    {"name": "sky", "kind": "background",
                     "x": 0.5, "y": 0.3},
                    {"name": "girl", "kind": "character",
                     "character": "girl", "x": 0.35, "y": 0.5},
                    {"name": "boy", "kind": "character",
                     "character": "boy", "x": 0.65, "y": 0.5},
                    {"name": "rain", "kind": "foreground",
                     "x": 0.5, "y": 0.5, "opacity": 0.6},
                ],
                "keyframes": [
                    {"frame": 0, "target": "girl", "property": "x",
                     "value": 0.35},
                    {"frame": 89, "target": "girl", "property": "x",
                     "value": 0.45},
                    {"frame": 45, "target": "boy", "property": "scale",
                     "value": 1.1},
                ]}

    def test_scene_keeps_character_parts(self):
        p = plan(scene=self.scene())
        layers = {layer["name"]: layer for layer in p["scene"]["layers"]}
        self.assertEqual(layers["girl"]["parts"],
                         plan()["parts"]["draw_order"])
        self.assertEqual(layers["boy"]["parts"],
                         plan("boy")["parts"]["draw_order"])
        self.assertEqual(p["scene"]["layer_count"], 4)
        self.assertEqual(p["scene"]["keyframe_count"], 3)

    def test_scene_without_character_rejected(self):
        bad = self.scene()
        bad["layers"] = [layer for layer in bad["layers"]
                         if layer["kind"] != "character"]
        with self.assertRaises(ValueError):
            cc.editable_scene_plan(bad)

    def test_duplicate_keyframe_rejected(self):
        bad = self.scene()
        bad["keyframes"].append({"frame": 0, "target": "girl",
                                "property": "x", "value": 0.4})
        with self.assertRaises(ValueError):
            cc.editable_scene_plan(bad)

    def test_unknown_keyframe_property_rejected(self):
        bad = self.scene()
        bad["keyframes"].append({"frame": 10, "target": "girl",
                                "property": "spin", "value": 5})
        with self.assertRaises(ValueError):
            cc.editable_scene_plan(bad)

    def test_scene_check_keeps_parts(self):
        check = cc.character_camera_check(plan(scene=self.scene()))
        self.assertTrue(check["ok"])
        self.assertFalse(any(f["code"] == "scene-parts-lost"
                             for f in check["findings"]))


class RegistryTests(unittest.TestCase):
    def test_handler_runs_and_reports(self):
        result = cc.HANDLERS["direct.character_camera"]({
            "character": "girl", "camera": base_camera(), "frames": 90})
        self.assertEqual(result["capability"], "direct.character_camera")
        self.assertTrue(result["ok"])
        self.assertEqual(result["parts"], 8)
        self.assertEqual(result["moves"], 2)

    def test_handler_needs_character_camera_frames(self):
        with self.assertRaises(ValueError):
            cc.HANDLERS["direct.character_camera"]({"frames": 90})

    def test_info_contract(self):
        self.assertIn("direct.character_camera", cc.INFO)
        purpose, inputs = cc.INFO["direct.character_camera"]
        self.assertIn("كاميرا", purpose)
        self.assertEqual(inputs, "character, camera, frames")

    def test_report_text_names_draw_order(self):
        text = cc.character_camera_text(plan())
        self.assertIn("back_braid", text)
        self.assertIn("face", text)


if __name__ == "__main__":
    unittest.main()
