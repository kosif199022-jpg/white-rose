"""اختبارات تدوير خلفيات الريل (white_rose.bg_rotation)."""
import unittest

from white_rose import bg_rotation

BACKGROUNDS = [
    {"id": "bg_fajr", "duration": 8.0, "moods": ["هادئ", "فجر"]},
    {"id": "bg_layl", "duration": 10.0, "moods": ["هادئ", "ليل"]},
    {"id": "bg_bahr", "duration": 6.0, "moods": ["فرح", "بحر"]},
    {"id": "bg_ghaym", "duration": 12.0, "moods": ["حزين", "غيم"]},
]

SHOTS = [
    {"id": "shot_1", "duration": 5.0, "moods": ["هادئ"]},
    {"id": "shot_2", "duration": 5.0, "moods": ["فرح"]},
    {"id": "shot_3", "duration": 5.0, "moods": ["حزين"]},
]


class NoRepeatTests(unittest.TestCase):
    def test_no_repeat_inside_one_reel(self):
        plan = bg_rotation.bg_rotation_plan(BACKGROUNDS, SHOTS)
        assigned = [a["background_id"] for a in plan["assignments"]]
        self.assertEqual(len(assigned), len(set(assigned)))
        self.assertEqual(plan["forced_repeats"], 0)
        self.assertEqual(len(plan["assignments"]), 3)

    def test_unused_backgrounds_reported(self):
        plan = bg_rotation.bg_rotation_plan(BACKGROUNDS, SHOTS)
        self.assertEqual(plan["unused_backgrounds"], ["bg_layl"])

    def test_clean_plan_ships(self):
        report = bg_rotation.bg_rotation_report(
            bg_rotation.bg_rotation_plan(BACKGROUNDS, SHOTS))
        self.assertEqual(report["capability"], "direct.bg_rotation")
        self.assertTrue(report["ok"])
        self.assertEqual(report["errors"], 0)
        self.assertIn("3 لقطة", report["text"])


class UsedBeforeTests(unittest.TestCase):
    def test_fresh_backgrounds_preferred_over_used(self):
        plan = bg_rotation.bg_rotation_plan(
            BACKGROUNDS, SHOTS, used_before=["bg_fajr"])
        by_shot = {a["shot_id"]: a for a in plan["assignments"]}
        # bg_fajr مستخدمة قبلًا وbg_layl جديدة وكلتاهما هادئة:
        # الجديدة تفوز.
        self.assertEqual(by_shot["shot_1"]["background_id"], "bg_layl")
        self.assertFalse(by_shot["shot_1"]["reused"])

    def test_all_used_before_still_no_in_reel_repeat(self):
        plan = bg_rotation.bg_rotation_plan(
            BACKGROUNDS, SHOTS,
            used_before=["bg_fajr", "bg_layl", "bg_bahr", "bg_ghaym"])
        assigned = [a["background_id"] for a in plan["assignments"]]
        self.assertEqual(len(assigned), len(set(assigned)))
        self.assertEqual(plan["forced_repeats"], 0)
        self.assertTrue(all(a["reused"] for a in plan["assignments"]))

    def test_least_used_before_wins_on_exhaustion(self):
        shots = SHOTS + [
            {"id": "shot_4", "duration": 5.0, "moods": ["هادئ"]},
            {"id": "shot_5", "duration": 5.0, "moods": ["هادئ"]},
        ]
        used = ["bg_fajr", "bg_fajr", "bg_fajr", "bg_layl"]
        plan = bg_rotation.bg_rotation_plan(BACKGROUNDS, shots, used)
        # اللقطة الخامسة اضطرارية (كل الخلفيات استُخدمت في الريل):
        # الأقل استخدامًا قبلًا بين المطابقة للمزاج هي bg_layl
        # (مرة واحدة) لا bg_fajr (3 مرات).
        fifth = plan["assignments"][4]
        self.assertTrue(fifth["forced_repeat"])
        self.assertEqual(fifth["background_id"], "bg_layl")
        self.assertEqual(plan["forced_repeats"], 1)


class MoodTests(unittest.TestCase):
    def test_mood_matched_when_available(self):
        plan = bg_rotation.bg_rotation_plan(BACKGROUNDS, SHOTS)
        by_shot = {a["shot_id"]: a for a in plan["assignments"]}
        self.assertTrue(by_shot["shot_1"]["matched_mood"])
        self.assertTrue(by_shot["shot_2"]["matched_mood"])
        self.assertTrue(by_shot["shot_3"]["matched_mood"])
        self.assertEqual(by_shot["shot_2"]["background_id"], "bg_bahr")
        self.assertEqual(by_shot["shot_3"]["background_id"], "bg_ghaym")

    def test_mood_mismatch_warned_not_hidden(self):
        shots = [{"id": "shot_x", "duration": 5.0,
                  "moods": ["لا_يوجد_مزاج_مطابق"]}]
        plan = bg_rotation.bg_rotation_plan(BACKGROUNDS, shots)
        self.assertFalse(plan["assignments"][0]["matched_mood"])
        self.assertEqual(plan["mood_mismatches"], 1)
        check = bg_rotation.bg_rotation_check(plan)
        self.assertTrue(check["ok"])
        self.assertTrue(any(f["code"] == "mood-mismatch"
                            for f in check["findings"]))

    def test_shot_without_moods_accepts_any(self):
        shots = [{"id": "shot_x", "duration": 5.0, "moods": []}]
        plan = bg_rotation.bg_rotation_plan(BACKGROUNDS, shots)
        self.assertTrue(plan["assignments"][0]["matched_mood"])


class ExhaustionTests(unittest.TestCase):
    def test_more_shots_than_backgrounds_forces_repeats(self):
        shots = [{"id": "shot_%d" % i, "duration": 5.0,
                  "moods": ["هادئ"]} for i in range(1, 7)]
        plan = bg_rotation.bg_rotation_plan(BACKGROUNDS, shots)
        self.assertEqual(len(plan["assignments"]), 6)
        self.assertEqual(plan["forced_repeats"], 2)
        # أول 4 بلا تكرار، ثم تكرار اضطراري معلَن.
        first_four = [a["background_id"]
                      for a in plan["assignments"][:4]]
        self.assertEqual(len(first_four), len(set(first_four)))
        self.assertTrue(all(a["forced_repeat"]
                            for a in plan["assignments"][4:]))
        check = bg_rotation.bg_rotation_check(plan)
        self.assertTrue(check["ok"])
        self.assertTrue(any(f["code"] == "forced-repeat"
                            for f in check["findings"]))

    def test_single_background_repeats_every_shot(self):
        one = [{"id": "bg_only", "duration": 30.0, "moods": ["هادئ"]}]
        shots = [{"id": "shot_%d" % i, "duration": 5.0,
                  "moods": ["هادئ"]} for i in range(1, 4)]
        plan = bg_rotation.bg_rotation_plan(one, shots)
        self.assertEqual(plan["forced_repeats"], 2)
        self.assertEqual(plan["unused_backgrounds"], [])


class EmptyAndInvalidTests(unittest.TestCase):
    def test_empty_shots_empty_plan(self):
        plan = bg_rotation.bg_rotation_plan(BACKGROUNDS, [])
        self.assertEqual(plan["assignments"], [])
        self.assertEqual(plan["shot_count"], 0)
        self.assertEqual(plan["unused_backgrounds"],
                         ["bg_fajr", "bg_layl", "bg_bahr", "bg_ghaym"])
        check = bg_rotation.bg_rotation_check(plan)
        self.assertTrue(check["ok"])

    def test_empty_everything(self):
        plan = bg_rotation.bg_rotation_plan([], [])
        self.assertEqual(plan["assignments"], [])
        self.assertEqual(plan["unused_backgrounds"], [])

    def test_shots_without_backgrounds_rejected(self):
        with self.assertRaises(ValueError):
            bg_rotation.bg_rotation_plan([], SHOTS)

    def test_duplicate_background_id_rejected(self):
        bad = BACKGROUNDS + [{"id": "bg_fajr", "duration": 5.0,
                              "moods": []}]
        with self.assertRaises(ValueError):
            bg_rotation.bg_rotation_plan(bad, SHOTS)

    def test_duplicate_shot_id_rejected(self):
        bad = SHOTS + [{"id": "shot_1", "duration": 5.0, "moods": []}]
        with self.assertRaises(ValueError):
            bg_rotation.bg_rotation_plan(BACKGROUNDS, bad)

    def test_bad_duration_rejected(self):
        bad = [{"id": "bg_x", "duration": 0, "moods": []}]
        with self.assertRaises(ValueError):
            bg_rotation.bg_rotation_plan(bad, SHOTS)
        bad_shot = [{"id": "shot_x", "duration": -1, "moods": []}]
        with self.assertRaises(ValueError):
            bg_rotation.bg_rotation_plan(BACKGROUNDS, bad_shot)

    def test_unknown_used_before_id_ignored(self):
        plan = bg_rotation.bg_rotation_plan(
            BACKGROUNDS, SHOTS, used_before=["bg_gone"])
        self.assertEqual(plan["forced_repeats"], 0)
        self.assertEqual(len(plan["assignments"]), 3)


class DeterminismAndHandlerTests(unittest.TestCase):
    def test_same_input_same_plan(self):
        first = bg_rotation.bg_rotation_plan(
            BACKGROUNDS, SHOTS, ["bg_fajr"])
        second = bg_rotation.bg_rotation_plan(
            BACKGROUNDS, SHOTS, ["bg_fajr"])
        self.assertEqual(first, second)

    def test_handler_registered_and_runs(self):
        result = bg_rotation.HANDLERS["direct.bg_rotation"]({
            "backgrounds": BACKGROUNDS, "shots": SHOTS,
            "used_before": ["bg_fajr"]})
        self.assertEqual(result["capability"], "direct.bg_rotation")
        self.assertTrue(result["ok"])
        self.assertEqual(len(result["assignments"]), 3)

    def test_handler_bad_payload_rejected(self):
        with self.assertRaises(ValueError):
            bg_rotation.HANDLERS["direct.bg_rotation"]({})
        with self.assertRaises(ValueError):
            bg_rotation.HANDLERS["direct.bg_rotation"](
                {"backgrounds": BACKGROUNDS})

    def test_info_names_capability(self):
        self.assertIn("direct.bg_rotation", bg_rotation.INFO)
        purpose, inputs = bg_rotation.INFO["direct.bg_rotation"]
        self.assertIn("بلا إعادة استخدام", purpose)
        self.assertEqual(inputs, "backgrounds, shots, used_before")


if __name__ == "__main__":
    unittest.main()
