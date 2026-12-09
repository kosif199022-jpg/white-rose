"""اختبارات دورة المشي الإجرائية (white_rose.walk_cycle)."""
import hashlib
import json
import math
import os
import unittest

from white_rose import core  # noqa: F401  (package loads)
from white_rose import rig_motion
from white_rose import walk_cycle as wc


def default_plan(**over):
    kw = {"leg_length": 100.0, "stride_length": 60.0,
          "steps_per_second": 2.0, "fps": 30, "cycles": 2}
    kw.update(over)
    plan = wc.walk_cycle_plan(**kw)
    assert plan["ok"], plan["errors"]
    return plan


# ------------------------------------------------------------------ الخطة

class PlanTests(unittest.TestCase):
    def test_defaults_derive_speed_distance_frames(self):
        plan = default_plan()
        self.assertEqual(plan["cycle_s"], 1.0)
        self.assertEqual(plan["duration_s"], 2.0)
        self.assertEqual(plan["frames"], 60)
        # سرعة = خطوة × إيقاع / 2 = 60 × 2 / 2.
        self.assertEqual(plan["speed_px_s"], 60.0)
        self.assertEqual(plan["distance_px"], 120.0)
        self.assertIn("fingerprint", plan)

    def test_unreachable_stride_rejected(self):
        plan = wc.walk_cycle_plan(leg_length=100.0, stride_length=200.0)
        self.assertFalse(plan["ok"])
        self.assertTrue(any("unreachable" in e for e in plan["errors"]))

    def test_thigh_shin_must_sum_to_leg(self):
        plan = wc.walk_cycle_plan(leg_length=100.0, thigh=40.0,
                                  shin=50.0)
        self.assertFalse(plan["ok"])

    def test_duration_rounds_to_whole_cycles(self):
        plan = wc.walk_cycle_plan(duration_s=2.4)
        self.assertTrue(plan["ok"])
        self.assertEqual(plan["cycles"], 2)
        self.assertEqual(plan["duration_s"], 2.0)

    def test_duration_cycle_mismatch_rejected(self):
        plan = wc.walk_cycle_plan(cycles=2, duration_s=2.5)
        self.assertFalse(plan["ok"])

    def test_fingerprint_validates_plan(self):
        plan = default_plan()
        tampered = dict(plan)
        tampered["stride_length"] = 80.0
        with self.assertRaises(ValueError):
            wc.walk_solve(tampered, 0.25)

    def test_auto_lean_grows_with_speed(self):
        slow = default_plan(steps_per_second=1.0)
        fast = default_plan(steps_per_second=4.0)
        self.assertLess(slow["lean_deg"], fast["lean_deg"])
        self.assertLessEqual(fast["lean_deg"], wc.LEAN_MAX_DEG)


# ------------------------------------------------------------------ أطوار الدورة

class PhaseTests(unittest.TestCase):
    def test_legs_alternate_stance_and_swing(self):
        plan = default_plan()
        # دعم مزدوج عند ضربة الكعب.
        pose = wc.walk_solve(plan, 0.0)
        self.assertTrue(pose["legs"]["left"]["stance"])
        self.assertTrue(pose["legs"]["right"]["stance"])
        # دعم مفرد في منتصف كل خطوة: رجل واقفة والأخرى متأرجحة.
        for phase in (0.25, 0.4, 0.7, 0.9):
            pose = wc.walk_solve(plan, phase)
            left = pose["legs"]["left"]
            right = pose["legs"]["right"]
            self.assertNotEqual(left["stance"], right["stance"])
            standing = left if left["stance"] else right
            swinging = right if left["stance"] else left
            # الواقفة على الأرض، والمتأرجحة في الهواء.
            self.assertEqual(standing["foot"][1], 0.0)
            self.assertGreater(swinging["foot"][1], 0.0)

    def test_stance_fraction_is_060(self):
        plan = default_plan()
        stance = [wc.walk_solve(plan, i / 120)["legs"]["left"]["stance"]
                  for i in range(120)]
        self.assertEqual(sum(stance), 72)

    def test_foot_pitch_keys_heel_flat_toeoff(self):
        plan = default_plan()
        self.assertAlmostEqual(
            wc.walk_solve(plan, 0.0)["legs"]["left"]["pitch_deg"], 25.0)
        self.assertAlmostEqual(
            wc.walk_solve(plan, 0.3)["legs"]["left"]["pitch_deg"], 0.0)
        self.assertAlmostEqual(
            wc.walk_solve(plan, 0.6)["legs"]["left"]["pitch_deg"], -35.0)

    def test_swing_foot_lifts_and_lands(self):
        plan = default_plan()
        lift = wc.walk_solve(plan, 0.8)["legs"]["left"]["foot"][1]
        self.assertAlmostEqual(lift, 8.0, places=4)  # 8٪ من 100
        self.assertEqual(
            wc.walk_solve(plan, 0.0)["legs"]["left"]["foot"][1], 0.0)
        self.assertEqual(
            wc.walk_solve(plan, 0.6)["legs"]["left"]["foot"][1], 0.0)

    def test_deterministic(self):
        plan = default_plan()
        for phase in (0.0, 0.123, 0.5, 0.777):
            self.assertEqual(wc.walk_solve(plan, phase),
                             wc.walk_solve(plan, phase))

    def test_solve_wraps_phase(self):
        plan = default_plan()
        self.assertEqual(wc.walk_solve(plan, 1.25),
                         wc.walk_solve(plan, 0.25))


# ------------------------------------------------------------------ موازنة الجذع

class TorsoTests(unittest.TestCase):
    def test_hip_height_within_bounds(self):
        plan = default_plan()
        heights = [wc.walk_solve(plan, i / 120)["hip_height"]
                   for i in range(120)]
        self.assertGreaterEqual(min(heights), 0.75 * 100.0)
        self.assertLessEqual(max(heights), 0.98 * 100.0)
        # الورك يتمايل: أعلى عند الدعم المزدوج وأدنى منتصف الوقوف.
        self.assertGreater(max(heights) - min(heights), 0.5)

    def test_torso_balance_within_limits(self):
        plan = default_plan()
        for i in range(120):
            torso = wc.walk_solve(plan, i / 120)["torso"]
            self.assertLessEqual(abs(torso["sway_x"]), 0.12 * 100.0)
            self.assertLessEqual(abs(torso["roll_deg"]), wc.ROLL_MAX_DEG)
            self.assertLessEqual(abs(torso["lean_deg"]),
                                 wc.LEAN_MAX_DEG + 1.0)
            self.assertLessEqual(abs(torso["arm_left_deg"]),
                                 wc.ARM_SWING_MAX_DEG)
            self.assertLessEqual(abs(torso["arm_right_deg"]),
                                 wc.ARM_SWING_MAX_DEG)

    def test_arms_swing_opposite_to_same_side_leg(self):
        plan = default_plan()
        pose = wc.walk_solve(plan, 0.25)
        # عند طور 0.25 الرجل اليسرى واقفة أمامًا؛ الذراع
        # اليسرى تتأرجح عكسها (للخلف)، واليمنى للأمام.
        self.assertLess(pose["torso"]["arm_left_deg"], 0.0)
        self.assertGreater(pose["torso"]["arm_right_deg"], 0.0)

    def test_knee_never_locked_nor_overbent(self):
        plan = default_plan()
        for i in range(120):
            pose = wc.walk_solve(plan, i / 120)
            for leg_d in pose["legs"].values():
                self.assertGreater(leg_d["knee_flex_deg"], 0.0)
                self.assertLessEqual(leg_d["knee_flex_deg"], 150.0)
                self.assertLessEqual(leg_d["reach"], 100.0)


# ------------------------------------------------------------------ سرعات مختلفة

class SpeedTests(unittest.TestCase):
    def test_slow_walk_checks_clean(self):
        plan = default_plan(steps_per_second=1.0, stride_length=40.0,
                            cycles=1)
        self.assertTrue(wc.walk_cycle_check(plan)["ok"])

    def test_fast_walk_checks_clean(self):
        plan = default_plan(steps_per_second=4.0, stride_length=90.0,
                            cycles=2)
        self.assertTrue(wc.walk_cycle_check(plan)["ok"])

    def test_near_max_stride_still_passes(self):
        # خطوة 190 مع رجل 100: الورك الأدنى ≈ 79.7 — فوق
        # حد 75٪، فالدورة تمر؛ والحد الهندسي الحقيقي هو
        # stride < 2·leg في الخطة نفسها.
        plan = default_plan(stride_length=190.0, cycles=1)
        check = wc.walk_cycle_check(plan)
        self.assertTrue(check["ok"])
        self.assertAlmostEqual(check["hip_height_min"], 79.7, places=0)

    def test_slide_detector_catches_tampered_stance_foot(self):
        plan = default_plan()
        keys = wc.walk_keyframes(plan)["frames_out"]
        tampered = json.loads(json.dumps(keys))
        # إطار 5: القدم اليسرى واقفة؛ أزحها 2 بكسل في العالم.
        self.assertTrue(tampered[5]["legs"]["left"]["stance"])
        tampered[5]["legs"]["left"]["foot"][0] += 2.0
        check = wc.walk_cycle_check(plan, frames=tampered)
        self.assertFalse(check["ok"])
        self.assertTrue(any(f["code"] == "walk-foot-slide"
                            for f in check["findings"]))

    def test_backward_direction_travels_backwards(self):
        plan = default_plan(direction=-1)
        keys = wc.walk_keyframes(plan)["frames_out"]
        self.assertLess(keys[-1]["hip"][0], keys[0]["hip"][0])
        self.assertAlmostEqual(keys[0]["hip"][0] - keys[-1]["hip"][0],
                               120.0, places=4)


# ------------------------------------------------------------------ keyframes

class KeyframeTests(unittest.TestCase):
    def test_keyframes_close_the_loop(self):
        plan = default_plan()
        keys = wc.walk_keyframes(plan)["frames_out"]
        self.assertEqual(len(keys), 61)  # 60 إطارًا + إطار الإغلاق
        first, at_cycle = keys[0], keys[30]
        self.assertAlmostEqual(at_cycle["hip"][0] - first["hip"][0],
                               60.0, places=4)
        for name in ("left", "right"):
            self.assertEqual(at_cycle["legs"][name]["foot_rel"],
                             first["legs"][name]["foot_rel"])
            self.assertAlmostEqual(at_cycle["legs"][name]["pitch_deg"],
                                   first["legs"][name]["pitch_deg"])
        self.assertAlmostEqual(at_cycle["hip_height"],
                               first["hip_height"], places=4)

    def test_keyframes_stance_foot_never_slides(self):
        plan = default_plan()
        keys = wc.walk_keyframes(plan)["frames_out"]
        check = wc.walk_cycle_check(plan, frames=keys)
        self.assertTrue(check["ok"])
        self.assertAlmostEqual(check["max_slide_px"], 0.0, places=4)

    def test_keyframes_are_valid_for_film_pipeline(self):
        # صيغة الإخراج: إطار، زمن، طور، ورك، رجلان، جذع —
        # وكل قيمة عددية محدودة.
        plan = default_plan()
        keys = wc.walk_keyframes(plan)["frames_out"]
        for i, f in enumerate(keys):
            self.assertEqual(f["frame"], i)
            self.assertAlmostEqual(f["t"], i / 30.0, places=6)
            self.assertTrue(0.0 <= f["phase"] < 1.0 or i == 60)
            self.assertEqual(len(f["hip"]), 2)
            for name in ("left", "right"):
                leg_d = f["legs"][name]
                self.assertEqual(len(leg_d["foot"]), 2)
                self.assertEqual(len(leg_d["knee"]), 2)
                self.assertTrue(all(math.isfinite(v)
                                    for v in leg_d["foot"]
                                    + leg_d["knee"]))
            self.assertTrue(all(math.isfinite(v)
                                for v in f["torso"].values()))

    def test_rig_export_replays_without_contact_warnings(self):
        plan = default_plan()
        rig_in = wc.walk_to_rig_inputs(plan)
        result = rig_motion.rig(rig_in)
        self.assertEqual(result["frame_count"], 60)
        self.assertEqual(result["contact_warnings"], [])
        # أقفال الوقوف موجودة للرجلين.
        for limb in rig_in["limbs"]:
            self.assertTrue(limb["locks"])
            self.assertEqual(limb["a"], 50.0)
            self.assertEqual(limb["b"], 50.0)

    def test_rig_export_rejects_too_many_frames(self):
        plan = default_plan(cycles=5)  # 150 إطارًا > حد rig
        with self.assertRaises(ValueError):
            wc.walk_to_rig_inputs(plan)


# ------------------------------------------------------------------ تقرير ومعالج

class ReportTests(unittest.TestCase):
    def test_report_clean(self):
        plan = default_plan()
        report = wc.walk_cycle_report(plan)
        self.assertTrue(report["ok"])
        self.assertEqual(report["capability"], "motion.walk_cycle")
        self.assertGreater(report["bob_px"], 0.0)
        self.assertIn("دورة مشي", report["text"])

    def test_handler_and_info(self):
        report = wc.HANDLERS["motion.walk_cycle"](
            {"leg_length": 100.0, "stride_length": 60.0,
             "steps_per_second": 2.0, "fps": 30, "cycles": 1})
        self.assertTrue(report["ok"])
        self.assertIn("motion.walk_cycle", wc.INFO)
        self.assertIn("motion.walk_cycle", wc.HANDLERS)
        with self.assertRaises(ValueError):
            wc.HANDLERS["motion.walk_cycle"]({"stride_length": 500.0,
                                              "leg_length": 100.0})

    def test_demo_file_hash_is_stable(self):
        path = os.path.join(os.path.dirname(__file__), "..", "examples",
                            "walk_cycle_demo.json")
        with open(path, "rb") as fh:
            raw = fh.read()
        demo = json.loads(raw)
        frames = demo["keyframes"]["frames_out"]
        canonical = json.dumps(frames, sort_keys=True).encode("utf-8")
        self.assertEqual(
            hashlib.sha256(canonical).hexdigest(),
            demo["keyframes_sha256"])
        self.assertTrue(demo["check"]["ok"])
        self.assertEqual(len(frames), 61)


if __name__ == "__main__":
    unittest.main()
