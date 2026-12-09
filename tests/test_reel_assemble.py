"""اختبارات تجميع الريل (white_rose.reel_assemble)."""
import copy
import json
import unittest

from white_rose import reel_assemble as ra

PAYLOAD = {
    "shots": [
        {"id": "s1", "duration": 4.0, "description": "لقطة افتتاحية تركيبية"},
        {"id": "s2", "duration": 3.5, "description": "لقطة وسطى تركيبية"},
        {"id": "s3", "duration": 2.5, "description": "لقطة ختامية تركيبية"},
    ],
    "audio": {"path": "audio/demo-synthetic.wav", "duration": 12.0},
    "text_lines": [
        {"text": "سطر تركيبي أول", "start": 0.5, "end": 3.5},
        {"text": "سطر تركيبي ثانٍ", "start": 4.5, "end": 7.5},
    ],
    "backgrounds": {"s1": "خلفية فجر تركيبية",
                    "s2": "خلفية غروب تركيبية",
                    "s3": "خلفية ليل تركيبية"},
    "outro": {"duration": 2.0, "text": "تابعونا — خاتمة تركيبية"},
}


def fresh():
    return copy.deepcopy(PAYLOAD)


class ValidPlanTests(unittest.TestCase):
    def test_total_equals_audio_duration(self):
        plan = ra.reel_assemble_plan(fresh())
        self.assertEqual(plan["duration_s"], 12.0)
        total = sum(s["duration"] for s in plan["segments"])
        self.assertEqual(total, plan["audio"]["duration"])

    def test_segments_back_to_back_from_zero(self):
        plan = ra.reel_assemble_plan(fresh())
        segs = plan["segments"]
        self.assertEqual(len(segs), 4)  # 3 لقطات + خاتمة
        self.assertEqual(segs[0]["start"], 0.0)
        self.assertEqual(segs[0]["id"], "s1")
        self.assertEqual(segs[1]["start"], 4.0)
        self.assertEqual(segs[2]["start"], 7.5)
        self.assertEqual(segs[3]["kind"], "outro")
        self.assertEqual(segs[3]["start"], 10.0)
        self.assertEqual(segs[3]["end"], 12.0)
        self.assertEqual(segs[0]["background"], "خلفية فجر تركيبية")

    def test_clean_plan_ships(self):
        report = ra.reel_assemble_report(ra.reel_assemble_plan(fresh()))
        self.assertEqual(report["capability"], "direct.reel_assemble")
        self.assertTrue(report["ok"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["shot_count"], 3)
        self.assertTrue(report["has_outro"])
        self.assertIn("12.000 ث", report["text"])

    def test_no_outro_ok(self):
        payload = fresh()
        del payload["outro"]
        payload["audio"]["duration"] = 10.0
        plan = ra.reel_assemble_plan(payload)
        self.assertEqual(plan["duration_s"], 10.0)
        self.assertFalse(any(s["kind"] == "outro"
                             for s in plan["segments"]))
        self.assertTrue(ra.reel_assemble_check(plan)["ok"])

    def test_backgrounds_as_list(self):
        payload = fresh()
        payload["backgrounds"] = [
            {"shot_id": "s1", "background": "خلفية فجر تركيبية"},
            {"shot_id": "s2", "background": "خلفية غروب تركيبية"},
            {"shot_id": "s3", "background": "خلفية ليل تركيبية"},
        ]
        plan = ra.reel_assemble_plan(payload)
        self.assertTrue(ra.reel_assemble_check(plan)["ok"])

    def test_missing_background_warns_but_ships(self):
        payload = fresh()
        del payload["backgrounds"]["s2"]
        check = ra.reel_assemble_check(ra.reel_assemble_plan(payload))
        self.assertTrue(check["ok"])
        self.assertTrue(any(f["code"] == "background-missing"
                            for f in check["findings"]))

    def test_plan_is_json_serializable(self):
        plan = ra.reel_assemble_plan(fresh())
        text = json.dumps(plan, ensure_ascii=False, sort_keys=True)
        self.assertEqual(json.loads(text)["duration_s"], 12.0)


class DurationGateTests(unittest.TestCase):
    def test_shots_total_must_match_audio(self):
        payload = fresh()
        payload["audio"]["duration"] = 11.0
        with self.assertRaises(ValueError):
            ra.reel_assemble_plan(payload)

    def test_handbuilt_mismatch_fails_check(self):
        plan = ra.reel_assemble_plan(fresh())
        plan["audio"]["duration"] = 9.0
        check = ra.reel_assemble_check(plan)
        self.assertFalse(check["ok"])
        self.assertTrue(any(f["code"] == "audio-duration-mismatch"
                            for f in check["findings"]))

    def test_missing_audio_rejected(self):
        payload = fresh()
        del payload["audio"]
        with self.assertRaises(ValueError):
            ra.reel_assemble_plan(payload)

    def test_handbuilt_missing_audio_fails_check(self):
        plan = ra.reel_assemble_plan(fresh())
        plan["audio"] = {}
        check = ra.reel_assemble_check(plan)
        self.assertFalse(check["ok"])
        self.assertTrue(any(f["code"] == "audio-missing"
                            for f in check["findings"]))

    def test_zero_duration_shot_rejected(self):
        payload = fresh()
        payload["shots"][0]["duration"] = 0
        with self.assertRaises(ValueError):
            ra.reel_assemble_plan(payload)

    def test_empty_shots_rejected(self):
        payload = fresh()
        payload["shots"] = []
        with self.assertRaises(ValueError):
            ra.reel_assemble_plan(payload)

    def test_duplicate_shot_id_rejected(self):
        payload = fresh()
        payload["shots"].append({"id": "s1", "duration": 1.0})
        with self.assertRaises(ValueError):
            ra.reel_assemble_plan(payload)


class CoverageAndFirstFrameTests(unittest.TestCase):
    def test_uncovered_shot_fails_check(self):
        plan = ra.reel_assemble_plan(fresh())
        plan["segments"] = [s for s in plan["segments"]
                            if s["id"] != "s2"]
        check = ra.reel_assemble_check(plan)
        self.assertFalse(check["ok"])
        self.assertTrue(any(f["code"] == "shot-uncovered"
                            for f in check["findings"]))

    def test_first_frame_black_fails_check(self):
        plan = ra.reel_assemble_plan(fresh())
        plan["segments"][0]["start"] = 0.5
        check = ra.reel_assemble_check(plan)
        self.assertFalse(check["ok"])
        self.assertTrue(any(f["code"] == "first-frame-black"
                            for f in check["findings"]))

    def test_gap_fails_check(self):
        plan = ra.reel_assemble_plan(fresh())
        plan["segments"][1]["start"] = 4.5
        plan["segments"][1]["end"] = 7.5
        check = ra.reel_assemble_check(plan)
        self.assertFalse(check["ok"])
        self.assertTrue(any(f["code"] == "timeline-gap"
                            for f in check["findings"]))


class TextGateTests(unittest.TestCase):
    def test_text_beyond_duration_rejected(self):
        payload = fresh()
        payload["text_lines"].append(
            {"text": "سطر متأخر", "start": 11.0, "end": 13.0})
        with self.assertRaises(ValueError):
            ra.reel_assemble_plan(payload)

    def test_text_before_zero_rejected(self):
        payload = fresh()
        payload["text_lines"].append(
            {"text": "سطر مبكر", "start": -1.0, "end": 1.0})
        with self.assertRaises(ValueError):
            ra.reel_assemble_plan(payload)

    def test_handbuilt_text_out_of_time_fails_check(self):
        plan = ra.reel_assemble_plan(fresh())
        plan["text_lines"].append(
            {"text": "سطر خارج", "start": 11.5, "end": 12.5})
        check = ra.reel_assemble_check(plan)
        self.assertFalse(check["ok"])
        self.assertTrue(any(f["code"] == "text-out-of-time"
                            for f in check["findings"]))

    def test_text_at_exact_bounds_ok(self):
        payload = fresh()
        payload["text_lines"].append(
            {"text": "سطر الحدود", "start": 0.0, "end": 12.0})
        self.assertTrue(ra.reel_assemble_check(
            ra.reel_assemble_plan(payload))["ok"])


class OutroGateTests(unittest.TestCase):
    def test_outro_in_middle_fails_check(self):
        plan = ra.reel_assemble_plan(fresh())
        outro = plan["segments"].pop()
        plan["segments"].insert(1, outro)
        check = ra.reel_assemble_check(plan)
        self.assertFalse(check["ok"])
        self.assertTrue(any(f["code"] == "outro-not-last"
                            for f in check["findings"]))

    def test_two_outros_fail_check(self):
        plan = ra.reel_assemble_plan(fresh())
        plan["segments"].append(dict(plan["segments"][-1]))
        check = ra.reel_assemble_check(plan)
        self.assertFalse(check["ok"])
        self.assertTrue(any(f["code"] == "outro-not-last"
                            for f in check["findings"]))


class HandlerTests(unittest.TestCase):
    def test_handler_registered_and_runs(self):
        result = ra.HANDLERS["direct.reel_assemble"](fresh())
        self.assertEqual(result["capability"], "direct.reel_assemble")
        self.assertTrue(result["ok"])
        self.assertEqual(result["segment_count"], 4)

    def test_handler_bad_payload_rejected(self):
        with self.assertRaises(ValueError):
            ra.HANDLERS["direct.reel_assemble"]({})
        with self.assertRaises(ValueError):
            ra.HANDLERS["direct.reel_assemble"]({"shots": []})

    def test_info_names_capability(self):
        self.assertIn("direct.reel_assemble", ra.INFO)
        purpose, inputs = ra.INFO["direct.reel_assemble"]
        self.assertIn("ريل", purpose)
        self.assertIn("shots", inputs)


if __name__ == "__main__":
    unittest.main()
