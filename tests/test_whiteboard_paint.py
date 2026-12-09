"""اختبارات ترتيب دهان الوايت بورد (white_rose.whiteboard_paint)."""
import copy
import unittest

from white_rose import whiteboard_paint as wp


def rose_scene():
    """مشهد تركيبي: رسم وردة — تخطيط ثم حبر ثم تعبئة ثم تفاصيل."""
    return [
        {"id": "sketch-stem", "layer": "sketch", "center": [800, 620]},
        {"id": "sketch-bloom", "layer": "sketch", "center": [800, 350],
         "area": 2.0},
        {"id": "sketch-leaf", "layer": "sketch", "center": [640, 640]},
        {"id": "ink-stem", "layer": "ink", "center": [800, 620],
         "after": ["sketch-stem"]},
        {"id": "ink-bloom", "layer": "ink", "center": [800, 350],
         "area": 2.0, "after": ["sketch-bloom"]},
        {"id": "ink-leaf", "layer": "ink", "center": [640, 640],
         "after": ["sketch-leaf"]},
        {"id": "fill-bloom", "layer": "fill", "center": [800, 350],
         "area": 3.0, "color": "red", "after": ["ink-bloom"]},
        {"id": "fill-leaf", "layer": "fill", "center": [640, 640],
         "area": 1.5, "color": "green", "after": ["ink-leaf"]},
        {"id": "detail-highlight", "layer": "detail",
         "center": [780, 320], "area": 0.5,
         "after": ["fill-bloom", "detail-thorn"]},
        {"id": "detail-thorn", "layer": "detail", "center": [790, 560],
         "area": 0.5, "after": ["ink-stem"]},
    ]


def plan(**kwargs):
    return wp.whiteboard_paint_plan(rose_scene(), **kwargs)


class PlanTests(unittest.TestCase):
    def test_valid_plan_passes(self):
        p = plan()
        check = wp.whiteboard_paint_check(p)
        self.assertTrue(check["ok"])
        self.assertEqual(check["errors"], 0)

    def test_layer_order_sketch_ink_fill_detail(self):
        p = plan()
        self.assertEqual(p["layers"] and [b["layer"] for b in p["layers"]],
                         ["sketch", "ink", "fill", "detail"])
        ranks = [wp._RANK[el["layer"]] for el in p["elements"]]
        self.assertEqual(ranks, sorted(ranks))

    def test_paint_order_lists_every_element_once(self):
        p = plan()
        self.assertEqual(sorted(p["paint_order"]),
                         sorted(el["id"] for el in rose_scene()))
        self.assertEqual(len(p["paint_order"]), len(set(p["paint_order"])))

    def test_timing_splits_add_up(self):
        p = plan(duration_s=12.0)
        self.assertAlmostEqual(p["draw_s"] + p["hold_s"], 12.0)
        self.assertAlmostEqual(
            sum(b["duration_s"] for b in p["layers"]), p["draw_s"], places=2)
        self.assertAlmostEqual(
            sum(el["duration_s"] for el in p["elements"]), p["draw_s"],
            places=2)

    def test_bigger_area_gets_more_time(self):
        p = plan()
        by_id = {el["id"]: el for el in p["elements"]}
        self.assertGreater(by_id["fill-bloom"]["duration_s"],
                           by_id["detail-thorn"]["duration_s"])

    def test_travel_not_longer_than_input_order(self):
        p = plan()
        self.assertLessEqual(p["travel_px"], p["travel_input_px"])
        self.assertGreaterEqual(p["travel_saved_px"], 0)

    def test_deterministic_plan(self):
        self.assertEqual(plan(), plan())

    def test_unknown_layer_rejected(self):
        bad = rose_scene()
        bad[0] = dict(bad[0], layer="shade")
        with self.assertRaises(ValueError):
            wp.whiteboard_paint_plan(bad)

    def test_duplicate_id_rejected(self):
        bad = rose_scene()
        bad.append(dict(bad[0]))
        with self.assertRaises(ValueError):
            wp.whiteboard_paint_plan(bad)

    def test_unknown_dependency_rejected(self):
        bad = rose_scene()
        bad[3] = dict(bad[3], after=["no-such-element"])
        with self.assertRaises(ValueError):
            wp.whiteboard_paint_plan(bad)

    def test_circular_dependency_rejected(self):
        bad = [{"id": "a", "layer": "sketch", "center": [100, 100],
                "after": ["b"]},
               {"id": "b", "layer": "sketch", "center": [200, 100],
                "after": ["a"]}]
        with self.assertRaises(ValueError):
            wp.whiteboard_paint_plan(bad)

    def test_empty_elements_rejected(self):
        with self.assertRaises(ValueError):
            wp.whiteboard_paint_plan([])


class CheckTests(unittest.TestCase):
    def _swapped(self, first_id, second_id):
        p = plan()
        order = list(p["paint_order"])
        i, j = order.index(first_id), order.index(second_id)
        order[i], order[j] = order[j], order[i]
        p = copy.deepcopy(p)
        p["paint_order"] = order
        return p

    def test_fill_before_sketch_rejected(self):
        p = self._swapped("fill-bloom", "sketch-leaf")
        check = wp.whiteboard_paint_check(p)
        self.assertFalse(check["ok"])
        self.assertTrue(any(f["code"] == "layer-inversion"
                            for f in check["findings"]))

    def test_ink_before_sketch_rejected(self):
        p = self._swapped("ink-stem", "sketch-bloom")
        check = wp.whiteboard_paint_check(p)
        self.assertFalse(check["ok"])
        self.assertTrue(any(f["code"] == "layer-inversion"
                            for f in check["findings"]))

    def test_dependency_before_rejected(self):
        # تبعية داخل طبقة واحدة: التظليل قبل الشوكة التي يعتمد عليها.
        p = self._swapped("detail-highlight", "detail-thorn")
        check = wp.whiteboard_paint_check(p)
        self.assertFalse(check["ok"])
        self.assertTrue(any(f["code"] == "dependency-before"
                            for f in check["findings"]))
        self.assertFalse(any(f["code"] == "layer-inversion"
                             for f in check["findings"]))

    def test_vanishing_element_detected(self):
        scene = rose_scene()
        scene[6] = dict(scene[6], visible_until_s=2.0)
        p = wp.whiteboard_paint_plan(scene, duration_s=12.0)
        check = wp.whiteboard_paint_check(p)
        self.assertFalse(check["ok"])
        self.assertTrue(any(f["code"] == "vanishes-at-end"
                            for f in check["findings"]))
        frame = wp.whiteboard_paint_frame(p, 12.0)
        self.assertNotIn("fill-bloom", frame["visible"])
        self.assertIn("fill-bloom", frame["painted"])

    def test_element_visible_until_end_is_fine(self):
        scene = rose_scene()
        scene[6] = dict(scene[6], visible_until_s=12.0)
        p = wp.whiteboard_paint_plan(scene, duration_s=12.0)
        self.assertTrue(wp.whiteboard_paint_check(p)["ok"])

    def test_coverage_error_on_missing_element(self):
        p = plan()
        p = copy.deepcopy(p)
        p["paint_order"] = p["paint_order"][:-1]
        check = wp.whiteboard_paint_check(p)
        self.assertFalse(check["ok"])
        self.assertTrue(any(f["code"] == "coverage"
                            for f in check["findings"]))

    def test_bad_plan_dict_rejected(self):
        check = wp.whiteboard_paint_check({})
        self.assertFalse(check["ok"])
        check = wp.whiteboard_paint_check("not-a-plan")
        self.assertFalse(check["ok"])

    def test_color_scatter_is_warning_only(self):
        scene = [
            {"id": "f-red-1", "layer": "fill", "center": [100, 100],
             "color": "red"},
            {"id": "f-green", "layer": "fill", "center": [300, 100],
             "color": "green"},
            {"id": "f-red-2", "layer": "fill", "center": [500, 100],
             "color": "red"},
        ]
        p = wp.whiteboard_paint_plan(scene, duration_s=6.0)
        check = wp.whiteboard_paint_check(p)
        self.assertTrue(check["ok"])
        self.assertTrue(any(f["code"] == "color-group-split"
                            for f in check["findings"]))


class FrameTests(unittest.TestCase):
    def test_frame_at_start_is_sketch(self):
        p = plan()
        frame = wp.whiteboard_paint_frame(p, 0.0)
        self.assertEqual(frame["phase"], "sketch")
        self.assertEqual(frame["painted"], [])

    def test_frame_at_end_is_done_and_all_visible(self):
        p = plan()
        frame = wp.whiteboard_paint_frame(p, 12.0)
        self.assertEqual(frame["phase"], "done")
        self.assertEqual(sorted(frame["visible"]), sorted(p["paint_order"]))
        self.assertEqual(sorted(frame["painted"]), sorted(p["paint_order"]))

    def test_frame_in_hold_phase(self):
        p = plan(duration_s=12.0)
        frame = wp.whiteboard_paint_frame(p, 11.0)
        self.assertEqual(frame["phase"], "hold")
        self.assertEqual(len(frame["painted"]), len(p["paint_order"]))

    def test_frame_is_deterministic(self):
        p = plan()
        self.assertEqual(wp.whiteboard_paint_frame(p, 3.7),
                         wp.whiteboard_paint_frame(p, 3.7))

    def test_frame_progress_grows_inside_element(self):
        p = plan()
        first = p["elements"][0]
        mid = first["start_s"] + first["duration_s"] / 2
        frame = wp.whiteboard_paint_frame(p, mid)
        self.assertEqual(frame["element"], first["id"])
        self.assertAlmostEqual(frame["progress"], 0.5, places=2)


class ReportTests(unittest.TestCase):
    def test_report_ok_and_text(self):
        report = wp.whiteboard_paint_report(plan())
        self.assertEqual(report["capability"], "visual.whiteboard_paint")
        self.assertTrue(report["ok"])
        self.assertIn("تخطيط", report["text"])
        self.assertIn("يُسلَّم", report["text"])

    def test_handler_registered_and_runs(self):
        result = wp.HANDLERS["visual.whiteboard_paint"](
            {"elements": rose_scene(), "duration_s": 12.0})
        self.assertEqual(result["capability"], "visual.whiteboard_paint")
        self.assertTrue(result["ok"])

    def test_handler_needs_elements(self):
        with self.assertRaises(ValueError):
            wp.HANDLERS["visual.whiteboard_paint"]({"duration_s": 12.0})

    def test_info_entry(self):
        self.assertIn("visual.whiteboard_paint", wp.INFO)
        purpose, inputs = wp.INFO["visual.whiteboard_paint"]
        self.assertIn("وايت بورد", purpose)
        self.assertIn("elements", inputs)


if __name__ == "__main__":
    unittest.main()
