"""اختبارات فحص جودة الفيلم (white_rose.film_qa).

لقطات تركيبية فقط؛ لا ملفات خارجية ولا رندر.
"""
import unittest

from white_rose import film_qa as fq


def _good_shot(name="shot-1", start=None, text="الوردة البيضاء"):
    shot = {
        "name": name, "kind": "cinematic", "duration_s": 5.0,
        "design": "وردة بيضاء في ضوء دافئ",
        "moves": [
            {"element": "camera", "action": "push-in",
             "start_s": 0.0, "end_s": 5.0, "parallax_depths": [0.3, 1.0]},
            {"element": "rose", "action": "rise",
             "start_s": 1.0, "end_s": 4.0},
        ],
        "lighting": {"key": "warm left", "rim": "cool right",
                     "haze": 0.2},
        "finish": {"grain": 0.02, "bloom": "edge", "vignette": 0.35,
                   "grade": "warm"},
        "labels": [{"text": text, "x": 340, "y": 1600, "w": 400, "h": 90,
                    "role": "callout", "face_camera": True}],
    }
    if start is not None:
        shot["start_s"] = start
    return shot


def _scores(**over):
    base = {k: 9.0 for k in fq._CRITIC_KEYS}
    base.update(over)
    return base


class PlanTests(unittest.TestCase):
    def test_empty_shots_rejected(self):
        with self.assertRaises(ValueError):
            fq.film_qa_plan([])

    def test_unknown_kind_rejected(self):
        with self.assertRaises(ValueError):
            fq.film_qa_plan([_good_shot() | {"kind": "epic"}])

    def test_nonpositive_duration_rejected(self):
        with self.assertRaises(ValueError):
            fq.film_qa_plan([_good_shot() | {"duration_s": 0}])

    def test_move_outside_shot_rejected(self):
        bad = _good_shot()
        bad["moves"] = [{"element": "camera", "action": "drift",
                         "start_s": 4.0, "end_s": 6.0}]
        with self.assertRaises(ValueError):
            fq.film_qa_plan([bad])

    def test_unknown_camera_kind_rejected(self):
        bad = _good_shot()
        bad["moves"] = [{"element": "camera", "action": "teleport",
                         "start_s": 0.0, "end_s": 5.0}]
        with self.assertRaises(ValueError):
            fq.film_qa_plan([bad])

    def test_sequential_starts_computed(self):
        plan = fq.film_qa_plan([_good_shot("a"), _good_shot("b")])
        self.assertEqual(plan["shots"][0]["start_s"], 0.0)
        self.assertEqual(plan["shots"][1]["start_s"], 5.0)
        self.assertEqual(plan["duration_s"], 10.0)


class HouseCheckTests(unittest.TestCase):
    def test_clean_shot_passes(self):
        plan = fq.film_qa_plan([_good_shot()],
                               approved_texts=["الوردة البيضاء"])
        check = fq.film_qa_check(plan)
        self.assertTrue(check["ok"])
        self.assertEqual(check["errors"], 0)
        self.assertEqual(check["findings"], [])

    def test_missing_camera_move_is_error(self):
        bad = _good_shot()
        bad["moves"] = [{"element": "rose", "action": "rise",
                         "start_s": 1.0, "end_s": 4.0}]
        check = fq.film_qa_check(fq.film_qa_plan([bad]))
        self.assertFalse(check["ok"])
        codes = [f["code"] for f in check["findings"]]
        self.assertIn("camera_move", codes)

    def test_no_key_light_is_error(self):
        bad = _good_shot()
        bad["lighting"] = {"haze": 0.2}
        check = fq.film_qa_check(fq.film_qa_plan([bad]))
        codes = [f["code"] for f in check["findings"]]
        self.assertIn("light", codes)
        self.assertFalse(check["ok"])

    def test_text_drifting_out_of_frame_is_error(self):
        bad = _good_shot()
        bad["labels"] = [{"text": "الوردة البيضاء", "x": 900, "y": 1600,
                          "w": 400, "h": 90, "x_end": 1200, "y_end": 1600}]
        check = fq.film_qa_check(fq.film_qa_plan([bad]))
        codes = [f["code"] for f in check["findings"]]
        self.assertIn("text_in_frame", codes)
        self.assertFalse(check["ok"])

    def test_wrong_duration_is_warning_not_error(self):
        bad = _good_shot()
        bad["duration_s"] = 2.0
        bad["moves"] = [
            {"element": "camera", "action": "push-in",
             "start_s": 0.0, "end_s": 2.0, "parallax_depths": [0.3, 1.0]}]
        check = fq.film_qa_check(fq.film_qa_plan([bad]))
        codes = [f["code"] for f in check["findings"]]
        self.assertIn("duration", codes)
        self.assertTrue(check["ok"])  # تحذير وحده لا يمنع الرندر

    def test_heavy_grain_and_flat_bloom_are_warnings(self):
        bad = _good_shot()
        bad["finish"] = {"grain": 0.4, "bloom": "flat"}
        check = fq.film_qa_check(fq.film_qa_plan([bad]))
        codes = [f["code"] for f in check["findings"]]
        self.assertIn("grain", codes)
        self.assertIn("bloom", codes)

    def test_two_reveals_at_once_is_warning(self):
        bad = _good_shot()
        bad["moves"] = [
            {"element": "camera", "action": "drift",
             "start_s": 0.0, "end_s": 5.0, "parallax_depths": [0.3, 1.0]},
            {"element": "rose", "action": "reveal",
             "start_s": 1.0, "end_s": 2.0},
            {"element": "leaf", "action": "appear",
             "start_s": 1.0, "end_s": 2.0},
        ]
        check = fq.film_qa_check(fq.film_qa_plan([bad]))
        codes = [f["code"] for f in check["findings"]]
        self.assertIn("one_idea", codes)

    def test_single_depth_is_parallax_warning(self):
        bad = _good_shot()
        bad["moves"] = [{"element": "camera", "action": "push-in",
                         "start_s": 0.0, "end_s": 5.0,
                         "parallax_depths": [1.0]}]
        check = fq.film_qa_check(fq.film_qa_plan([bad]))
        codes = [f["code"] for f in check["findings"]]
        self.assertIn("parallax", codes)

    def test_callout_not_square_is_warning(self):
        bad = _good_shot()
        bad["labels"][0]["face_camera"] = False
        check = fq.film_qa_check(fq.film_qa_plan([bad]))
        codes = [f["code"] for f in check["findings"]]
        self.assertIn("label_square", codes)

    def test_no_haze_is_warning(self):
        bad = _good_shot()
        bad["lighting"] = {"key": "warm left", "rim": "cool right"}
        check = fq.film_qa_check(fq.film_qa_plan([bad]))
        codes = [f["code"] for f in check["findings"]]
        self.assertIn("haze", codes)


class SequenceCheckTests(unittest.TestCase):
    def test_time_jumping_cut_rejected_with_rule(self):
        plan = fq.film_qa_plan(
            [_good_shot("a", start=0.0), _good_shot("b", start=7.5)],
            approved_texts=["الوردة البيضاء"])
        check = fq.film_qa_check(plan)
        self.assertFalse(check["ok"])
        jump = [f for f in check["findings"]
                if f["code"] == "cut_time_jump"]
        self.assertEqual(len(jump), 1)
        self.assertEqual(jump[0]["shot"], "b")
        self.assertIn("2.5", jump[0]["message"])

    def test_continuous_cuts_pass(self):
        plan = fq.film_qa_plan(
            [_good_shot("a", start=0.0), _good_shot("b", start=5.0)],
            approved_texts=["الوردة البيضاء"])
        self.assertTrue(fq.film_qa_check(plan)["ok"])

    def test_unapproved_text_rejected_with_rule(self):
        plan = fq.film_qa_plan(
            [_good_shot(text="نص لم يعتمده أحد")],
            approved_texts=["الوردة البيضاء"])
        check = fq.film_qa_check(plan)
        self.assertFalse(check["ok"])
        bad = [f for f in check["findings"]
               if f["code"] == "unapproved_text"]
        self.assertEqual(len(bad), 1)
        self.assertIn("نص لم يعتمده أحد", bad[0]["message"])

    def test_no_approved_list_means_no_text_gate(self):
        plan = fq.film_qa_plan([_good_shot(text="أي نص")])
        codes = [f["code"] for f in fq.film_qa_check(plan)["findings"]]
        self.assertNotIn("unapproved_text", codes)


class CriticTests(unittest.TestCase):
    def test_all_scores_ship(self):
        plan = fq.critic_plan(_scores())
        check = fq.critic_check(plan)
        self.assertTrue(check["ship"])
        self.assertTrue(check["ok"])
        self.assertEqual(check["min_score"], 9.0)

    def test_below_ship_does_not_ship_and_names_worst3(self):
        plan = fq.critic_plan(_scores(motion_alive=4.0, collision=6.0,
                                      readability=7.0))
        check = fq.critic_check(plan)
        self.assertFalse(check["ship"])
        self.assertEqual(check["errors"], 3)
        self.assertEqual(check["worst3"],
                         ["motion_alive", "collision", "readability"])
        self.assertEqual(check["min_score"], 4.0)

    def test_missing_score_rejected(self):
        scores = _scores()
        del scores["collision"]
        with self.assertRaises(ValueError):
            fq.critic_plan(scores)

    def test_out_of_range_score_rejected(self):
        with self.assertRaises(ValueError):
            fq.critic_plan(_scores(readability=11.0))

    def test_critic_text_names_verdict(self):
        text = fq.critic_text(fq.critic_plan(_scores(motion_alive=5.0)))
        self.assertIn("لا يُشحَن", text)
        self.assertIn("الحركة حية", text)


class ReportTests(unittest.TestCase):
    def test_full_report_is_complete_json(self):
        plan = fq.film_qa_plan(
            [_good_shot("a"), _good_shot("b", start=7.5)],
            approved_texts=["الوردة البيضاء"])
        critic = fq.critic_plan(_scores(motion_alive=5.0))
        report = fq.film_check_report(plan, critic)
        self.assertEqual(report["capability"], "edit.film_qa")
        self.assertFalse(report["ok"])
        self.assertEqual(report["shots"], 2)
        self.assertGreater(report["errors"], 0)
        self.assertIn("cut_time_jump",
                      [f["code"] for f in report["findings"]])
        self.assertEqual(len(report["rules_checked"]), 12)
        self.assertFalse(report["critic"]["ship"])
        self.assertEqual(report["critic"]["worst3"][0], "motion_alive")
        self.assertIn("ممنوع الرندر", report["text"])
        self.assertIn("لا يُشحَن", report["text"])

    def test_clean_report_ok(self):
        plan = fq.film_qa_plan([_good_shot()],
                               approved_texts=["الوردة البيضاء"])
        report = fq.film_check_report(plan)
        self.assertTrue(report["ok"])
        self.assertNotIn("critic", report)
        self.assertIn("جاهز للرندر", report["text"])


class HandlerTests(unittest.TestCase):
    def test_handler_runs_and_registers(self):
        self.assertIn("edit.film_qa", fq.HANDLERS)
        self.assertIn("edit.film_qa", fq.INFO)
        result = fq.HANDLERS["edit.film_qa"]({
            "shots": [_good_shot()],
            "approved_texts": ["الوردة البيضاء"],
            "critic": {"scores": _scores()}})
        self.assertEqual(result["capability"], "edit.film_qa")
        self.assertTrue(result["ok"])
        self.assertTrue(result["critic"]["ship"])

    def test_handler_needs_shots(self):
        with self.assertRaises(ValueError):
            fq.HANDLERS["edit.film_qa"]({})

    def test_house_rules_are_ten(self):
        self.assertEqual(len(fq.HOUSE_RULES), 10)
        self.assertEqual(len(fq.CRITIC_CRITERIA), 8)


if __name__ == "__main__":
    unittest.main()
