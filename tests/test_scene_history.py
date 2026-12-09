"""اختبارات تاريخ تعديلات المشهد (white_rose.scene_history)."""
import copy
import json
import unittest

from white_rose import scene_history as sh

S1 = {"id": "s1", "points": [[0, 0], [10, 20]], "color": "red"}
S2 = {"id": "s2", "points": [[5, 5], [15, 25]], "color": "blue"}
S3 = {"id": "s3", "points": [[2, 2]], "color": "green"}


def scene(*strokes, look="light"):
    return {"strokes": [copy.deepcopy(s) for s in strokes],
            "look": look}


class AddUndoRedoTests(unittest.TestCase):
    def test_add_then_undo_restores_exact_scene(self):
        before = scene()
        h = sh.new_history(before)
        sh.apply_op(h, {"op": "add_stroke", "stroke": S1})
        self.assertEqual(h["scene"], scene(S1))
        self.assertTrue(sh.undo(h))
        self.assertEqual(h["scene"], before)

    def test_redo_after_undo_reapplies(self):
        h = sh.new_history(scene())
        sh.apply_op(h, {"op": "add_stroke", "stroke": S1})
        sh.undo(h)
        self.assertTrue(sh.redo(h))
        self.assertEqual(h["scene"], scene(S1))

    def test_undo_on_empty_stack_is_safe(self):
        h = sh.new_history(scene(S1))
        self.assertFalse(sh.undo(h))
        self.assertEqual(h["scene"], scene(S1))

    def test_redo_on_empty_stack_is_safe(self):
        h = sh.new_history(scene(S1))
        self.assertFalse(sh.redo(h))
        self.assertEqual(h["scene"], scene(S1))

    def test_new_op_after_undo_clears_redo(self):
        h = sh.new_history(scene())
        sh.apply_op(h, {"op": "add_stroke", "stroke": S1})
        sh.apply_op(h, {"op": "add_stroke", "stroke": S2})
        self.assertTrue(sh.undo(h))
        self.assertTrue(sh.redo(h))  # الإعادة متاحة قبل العملية الجديدة
        self.assertTrue(sh.undo(h))
        sh.apply_op(h, {"op": "add_stroke", "stroke": S3})
        self.assertFalse(sh.redo(h))  # العملية الجديدة مسحت الإعادة
        self.assertEqual([s["id"] for s in h["scene"]["strokes"]],
                         ["s1", "s3"])

    def test_multi_step_undo_redo_exact(self):
        h = sh.new_history(scene())
        states = []
        sh.apply_op(h, {"op": "add_stroke", "stroke": S1})
        states.append(copy.deepcopy(h["scene"]))
        sh.apply_op(h, {"op": "add_stroke", "stroke": S2})
        states.append(copy.deepcopy(h["scene"]))
        sh.apply_op(h, {"op": "set_look", "look": "dark"})
        states.append(copy.deepcopy(h["scene"]))
        for expected in reversed(states[:-1]):
            self.assertTrue(sh.undo(h))
            self.assertEqual(h["scene"], expected)
        self.assertTrue(sh.undo(h))
        self.assertEqual(h["scene"], scene())
        for expected in states:
            self.assertTrue(sh.redo(h))
            self.assertEqual(h["scene"], expected)

    def test_history_does_not_alias_input_scene(self):
        original = scene(S1)
        h = sh.new_history(original)
        original["strokes"][0]["points"][0][0] = 999
        original["look"] = "changed"
        self.assertEqual(h["scene"], scene(S1))

    def test_history_scene_returns_copy(self):
        h = sh.new_history(scene(S1))
        got = sh.history_scene(h)
        got["strokes"][0]["points"][0][0] = 999
        self.assertEqual(h["scene"], scene(S1))


class MoveDeleteLookReorderTests(unittest.TestCase):
    def test_move_shifts_points_and_undo_restores(self):
        h = sh.new_history(scene(S1, S2))
        before = copy.deepcopy(h["scene"])
        sh.apply_op(h, {"op": "move_stroke", "id": "s1",
                        "dx": 3, "dy": -4})
        self.assertEqual(h["scene"]["strokes"][0]["points"],
                         [[3, -4], [13, 16]])
        self.assertEqual(h["scene"]["strokes"][1], S2)
        self.assertTrue(sh.undo(h))
        self.assertEqual(h["scene"], before)

    def test_move_missing_stroke_fails_politely(self):
        h = sh.new_history(scene(S1))
        with self.assertRaises(ValueError):
            sh.apply_op(h, {"op": "move_stroke", "id": "nope",
                            "dx": 1, "dy": 1})
        self.assertEqual(h["scene"], scene(S1))
        self.assertEqual(h["undo"], [])

    def test_delete_removes_and_undo_restores(self):
        h = sh.new_history(scene(S1, S2))
        sh.apply_op(h, {"op": "delete_stroke", "id": "s1"})
        self.assertEqual([s["id"] for s in h["scene"]["strokes"]],
                         ["s2"])
        self.assertTrue(sh.undo(h))
        self.assertEqual(h["scene"], scene(S1, S2))

    def test_delete_missing_stroke_fails_politely(self):
        h = sh.new_history(scene(S1))
        with self.assertRaises(ValueError):
            sh.apply_op(h, {"op": "delete_stroke", "id": "ghost"})
        self.assertEqual(h["scene"], scene(S1))
        self.assertEqual(h["undo"], [])
        self.assertEqual(h["log"], [])

    def test_set_look_and_undo_restores_previous(self):
        h = sh.new_history(scene(S1, look="light"))
        sh.apply_op(h, {"op": "set_look",
                        "look": {"name": "night", "warmth": 0.2}})
        self.assertEqual(h["scene"]["look"],
                         {"name": "night", "warmth": 0.2})
        self.assertTrue(sh.undo(h))
        self.assertEqual(h["scene"]["look"], "light")
        self.assertTrue(sh.redo(h))
        self.assertEqual(h["scene"]["look"],
                         {"name": "night", "warmth": 0.2})

    def test_reorder_and_undo_restores_order(self):
        h = sh.new_history(scene(S1, S2, S3))
        sh.apply_op(h, {"op": "reorder_strokes",
                        "order": ["s3", "s1", "s2"]})
        self.assertEqual([s["id"] for s in h["scene"]["strokes"]],
                         ["s3", "s1", "s2"])
        self.assertTrue(sh.undo(h))
        self.assertEqual([s["id"] for s in h["scene"]["strokes"]],
                         ["s1", "s2", "s3"])

    def test_reorder_incomplete_or_duplicate_rejected(self):
        h = sh.new_history(scene(S1, S2))
        for bad in (["s1"], ["s1", "s2", "s3"], ["s1", "s1"],
                    ["s1", "ghost"]):
            with self.assertRaises(ValueError, msg=str(bad)):
                sh.apply_op(h, {"op": "reorder_strokes",
                                "order": bad})
        self.assertEqual(h["scene"], scene(S1, S2))
        self.assertEqual(h["undo"], [])


class ValidationTests(unittest.TestCase):
    def test_add_duplicate_id_rejected(self):
        h = sh.new_history(scene(S1))
        with self.assertRaises(ValueError):
            sh.apply_op(h, {"op": "add_stroke", "stroke": S1})
        self.assertEqual(h["undo"], [])

    def test_unknown_op_rejected(self):
        h = sh.new_history(scene())
        with self.assertRaises(ValueError):
            sh.apply_op(h, {"op": "explode"})
        self.assertEqual(h["scene"], scene())

    def test_add_stroke_without_id_rejected(self):
        h = sh.new_history(scene())
        with self.assertRaises(ValueError):
            sh.apply_op(h, {"op": "add_stroke",
                            "stroke": {"points": [[0, 0]]}})

    def test_move_non_numeric_delta_rejected(self):
        h = sh.new_history(scene(S1))
        with self.assertRaises(ValueError):
            sh.apply_op(h, {"op": "move_stroke", "id": "s1",
                            "dx": "left", "dy": 0})

    def test_bad_scene_rejected(self):
        with self.assertRaises(ValueError):
            sh.new_history({"strokes": [{"points": []}], "look": None})
        with self.assertRaises(ValueError):
            sh.new_history({"strokes": [S1, S1], "look": None})


class SerializeTests(unittest.TestCase):
    def test_serialize_roundtrip_preserves_history(self):
        h = sh.new_history(scene())
        sh.apply_op(h, {"op": "add_stroke", "stroke": S1})
        sh.apply_op(h, {"op": "add_stroke", "stroke": S2})
        sh.apply_op(h, {"op": "set_look", "look": "dark"})
        sh.undo(h)
        text = sh.scene_history_serialize(h)
        loaded = sh.scene_history_deserialize(text)
        self.assertEqual(loaded, h)
        self.assertEqual(loaded["scene"], scene(S1, S2))
        self.assertEqual(len(loaded["undo"]), 2)
        self.assertEqual(len(loaded["redo"]), 1)

    def test_undo_and_redo_work_after_reload(self):
        h = sh.new_history(scene())
        sh.apply_op(h, {"op": "add_stroke", "stroke": S1})
        sh.apply_op(h, {"op": "add_stroke", "stroke": S2})
        sh.undo(h)
        loaded = sh.scene_history_deserialize(
            sh.scene_history_serialize(h))
        self.assertTrue(sh.undo(loaded))
        self.assertEqual(loaded["scene"], scene())
        self.assertTrue(sh.redo(loaded))
        self.assertEqual(loaded["scene"], scene(S1))
        self.assertTrue(sh.redo(loaded))
        self.assertEqual(loaded["scene"], scene(S1, S2))

    def test_serialize_is_deterministic(self):
        h = sh.new_history(scene())
        sh.apply_op(h, {"op": "add_stroke", "stroke": S1})
        sh.apply_op(h, {"op": "set_look", "look": "dark"})
        self.assertEqual(sh.scene_history_serialize(h),
                         sh.scene_history_serialize(h))

    def test_deserialize_bad_kind_rejected(self):
        with self.assertRaises(ValueError):
            sh.scene_history_deserialize(
                json.dumps({"kind": "other/1", "scene": scene(),
                            "undo": [], "redo": [], "log": []}))
        with self.assertRaises(ValueError):
            sh.scene_history_deserialize("not json{")


class PlanReportHandlerTests(unittest.TestCase):
    OPS = [{"op": "add_stroke", "stroke": S1},
           {"op": "add_stroke", "stroke": S2},
           {"op": "delete_stroke", "id": "ghost"},
           {"op": "set_look", "look": "dark"}]

    def test_plan_applies_good_ops_and_records_failure(self):
        plan = sh.scene_history_plan(scene(), self.OPS)
        self.assertEqual(plan["applied"], 3)
        self.assertEqual(plan["failed"], 1)
        self.assertFalse(plan["ops"][2]["ok"])
        self.assertIn("ghost", plan["ops"][2]["error"])
        self.assertEqual(plan["scene"], scene(S1, S2, look="dark"))
        self.assertEqual(plan["undo_depth"], 3)
        self.assertTrue(plan["can_undo"])
        self.assertFalse(plan["can_redo"])

    def test_plan_check_blocks_failed_op(self):
        plan = sh.scene_history_plan(scene(), self.OPS)
        check = sh.scene_history_check(plan)
        self.assertFalse(check["ok"])
        self.assertEqual(check["errors"], 1)
        self.assertTrue(any(f["code"] == "op-failed"
                            for f in check["findings"]))

    def test_clean_plan_report_ships(self):
        plan = sh.scene_history_plan(
            scene(), self.OPS[:2] + self.OPS[3:])
        report = sh.scene_history_report(plan)
        self.assertEqual(report["capability"], "edit.scene_history")
        self.assertTrue(report["ok"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["undo_depth"], 3)
        self.assertIn("2 stroke", report["text"])
        self.assertIn("تُسلَّم", report["text"])

    def test_plan_history_roundtrips(self):
        plan = sh.scene_history_plan(scene(), self.OPS[:2])
        loaded = sh.scene_history_deserialize(
            sh.scene_history_serialize(plan["history"]))
        self.assertEqual(loaded["scene"], scene(S1, S2))
        self.assertTrue(sh.undo(loaded))
        self.assertEqual(loaded["scene"], scene(S1))

    def test_handler_runs_and_bad_payload_rejected(self):
        result = sh.HANDLERS["edit.scene_history"](
            {"scene": scene(), "ops": self.OPS[:2]})
        self.assertEqual(result["capability"], "edit.scene_history")
        self.assertTrue(result["ok"])
        self.assertEqual(len(result["scene"]["strokes"]), 2)
        with self.assertRaises(ValueError):
            sh.HANDLERS["edit.scene_history"]({})
        with self.assertRaises(ValueError):
            sh.HANDLERS["edit.scene_history"]({"scene": 42})

    def test_handler_continues_loaded_history(self):
        h = sh.new_history(scene())
        sh.apply_op(h, {"op": "add_stroke", "stroke": S1})
        saved = sh.scene_history_serialize(h)
        result = sh.HANDLERS["edit.scene_history"](
            {"history": saved,
             "ops": [{"op": "add_stroke", "stroke": S2}]})
        self.assertTrue(result["ok"])
        self.assertEqual(len(result["scene"]["strokes"]), 2)
        self.assertEqual(result["undo_depth"], 2)

    def test_info_names_capability(self):
        self.assertIn("edit.scene_history", sh.INFO)
        purpose, inputs = sh.INFO["edit.scene_history"]
        self.assertIn("تراجع", purpose)
        self.assertEqual(inputs, "scene, ops")


if __name__ == "__main__":
    unittest.main()
