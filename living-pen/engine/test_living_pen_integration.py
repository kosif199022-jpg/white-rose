"""Tests for the integrated Living Pen capabilities.

Covers the five modules ported from the deep analysis into the engine as
real code: risk_gate, cove, delivery, anatomy, deterministic.

Run:  PYTHONPATH=engine python3 -m unittest test_living_pen_integration -v
"""

import json
import math
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

import anatomy
import cove
import delivery
import deterministic
import risk_gate
import think_framework
from risk_gate import CheckpointRequired, RiskLevel


_ROSE_CLI = Path(__file__).with_name("rose.py")


@unittest.skipUnless(_ROSE_CLI.exists(),
                     "rose.py CLI is not shipped in this tree "
                     "(skill subset); the registration check runs "
                     "where rose.py exists")
class PenCLIRegistrationTests(unittest.TestCase):
    def test_pen_cli_preserves_merged_commands(self):
        cli = _ROSE_CLI
        for command in ("frame-exchange", "kosif-fusion", "native-wave2",
                        "workforce-verify"):
            with self.subTest(command=command):
                result = subprocess.run(
                    [sys.executable, str(cli), "pen", command, "--help"],
                    capture_output=True, timeout=15,
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(f"pen {command}".encode(), result.stdout)


class RiskGateTests(unittest.TestCase):
    def test_low_step_passes_without_approval(self):
        level = risk_gate.gate_step("draw a line", "draw a light line",
                                    step_name="draw")
        self.assertEqual(level, RiskLevel.LOW)

    def test_payment_is_critical_arabic_and_english(self):
        self.assertEqual(risk_gate.classify("pay the subscription"),
                         RiskLevel.CRITICAL)
        self.assertEqual(risk_gate.classify("ادفع الاشتراك"),
                         RiskLevel.CRITICAL)
        self.assertEqual(risk_gate.classify("enter the OTP code"),
                         RiskLevel.CRITICAL)
        self.assertEqual(risk_gate.classify("أدخل رمز التحقق"),
                         RiskLevel.CRITICAL)

    def test_destructive_is_high(self):
        self.assertEqual(risk_gate.classify("delete the layer"),
                         RiskLevel.HIGH)
        self.assertEqual(risk_gate.classify("احذف الملف نهائيا"),
                         RiskLevel.HIGH)

    def test_botcheck_is_high(self):
        self.assertEqual(risk_gate.classify("solve the captcha"),
                         RiskLevel.HIGH)

    def test_big_spend_is_high(self):
        # "order" carries no critical/destructive pattern, so the value
        # alone decides: >= 1000 is HIGH, below it is LOW.
        level = risk_gate.evaluate_step("order paper", value=5000)
        self.assertEqual(level, RiskLevel.HIGH)
        level = risk_gate.evaluate_step("order paper", value=50)
        self.assertEqual(level, RiskLevel.LOW)

    def test_external_send_is_at_least_medium(self):
        level = risk_gate.evaluate_step("publish the reel",
                                        is_external_send=True)
        self.assertEqual(level, RiskLevel.MEDIUM)

    def test_checkpoint_required_for_high(self):
        with self.assertRaises(CheckpointRequired):
            risk_gate.gate_step("delete the file", approved=False)
        # Approved high steps pass.
        level = risk_gate.gate_step("delete the file", approved=True)
        self.assertEqual(level, RiskLevel.HIGH)

    def test_checkpoint_required_for_critical(self):
        with self.assertRaises(CheckpointRequired):
            risk_gate.gate_step("pay with card", approved=False)

    def test_checkpoint_required_is_single_source(self):
        # Audit 2026-12-07: think_framework used to define its own
        # identical CheckpointRequired; it now re-exports risk_gate's,
        # so a checkpoint raised by think_framework is caught by a
        # handler written against risk_gate.
        self.assertIs(think_framework.CheckpointRequired,
                      CheckpointRequired)
        with self.assertRaises(CheckpointRequired):
            think_framework.check_checkpoint("pay the invoice")


class CoVeTests(unittest.TestCase):
    def test_factored_loop_catches_wrong_number(self):
        draft = "The head is 8 units tall and the book has 500 pages."
        facts = {"8": "8", "500": "300"}
        result = cove.verify_draft(draft, facts)
        # 2 number questions + 1 "X is Y" question = 3 verifications.
        self.assertEqual(len(result.verifications), 3)
        self.assertEqual(len(result.inconsistent), 1)
        self.assertTrue(result.changed)
        self.assertIn("UNVERIFIED", result.revised)

    def test_factored_loop_passes_true_draft(self):
        draft = "The head is 8 units tall."
        facts = {"8": "8"}
        result = cove.verify_draft(draft, facts)
        self.assertEqual(result.inconsistent, [])
        self.assertFalse(result.changed)
        self.assertEqual(result.revised, draft)

    def test_answerer_never_sees_draft(self):
        seen = []

        def spying_answer(question):
            seen.append(question)
            return "8"

        result = cove.run_cove(
            "SECRET-DRAFT-123", cove.fact_questions, spying_answer,
            cove.revise_mark)
        for question in seen:
            self.assertNotIn("SECRET-DRAFT-123", question)

    def test_empty_answer_is_inconsistent(self):
        result = cove.run_cove("The value is 42.",
                               lambda d: ["What is the value?"],
                               lambda q: "",
                               cove.revise_mark)
        self.assertEqual(len(result.inconsistent), 1)


class DeliveryTests(unittest.TestCase):
    def test_canonical_spec_passes(self):
        self.assertTrue(delivery.passes(delivery.delivery_spec()))

    def test_loudness_ceiling(self):
        spec = delivery.delivery_spec()
        spec["loudness_lufs"] = -10.0
        self.assertFalse(delivery.passes(spec))
        spec["loudness_lufs"] = -16.0  # quieter is allowed
        self.assertTrue(delivery.passes(spec))

    def test_true_peak_ceiling(self):
        spec = delivery.delivery_spec()
        spec["true_peak_dbtp"] = 0.0
        self.assertIn("dBTP", delivery.check_delivery(spec)[0])

    def test_music_bed(self):
        spec = delivery.delivery_spec()
        spec["music_under_speech_db"] = -10.0
        self.assertFalse(delivery.passes(spec))

    def test_codec_and_pix_fmt(self):
        spec = delivery.delivery_spec()
        spec["codec"] = "vp9"
        spec["pix_fmt"] = "yuv444p"
        violations = delivery.check_delivery(spec)
        self.assertEqual(len(violations), 2)

    def test_caption_rules(self):
        spec = delivery.delivery_spec()
        spec["captions"] = [
            {"text": "short line", "duration_s": 3.0},
            {"text": "x" * 43, "duration_s": 3.0},
            {"text": "a\nb\nc", "duration_s": 3.0},
            {"text": "too fast", "duration_s": 0.5},
            {"text": "too slow", "duration_s": 9.0},
        ]
        violations = delivery.check_delivery(spec)
        self.assertEqual(len(violations), 4)


class AnatomyTests(unittest.TestCase):
    def test_head_thirds_and_eye_line(self):
        lm = anatomy.head_landmarks(300)
        self.assertAlmostEqual(lm["eye_line_y"], 150.0)
        self.assertAlmostEqual(lm["brow_y"], 100.0)
        self.assertAlmostEqual(lm["nose_base_y"], 200.0)
        self.assertAlmostEqual(lm["chin_y"], 300.0)
        self.assertAlmostEqual(lm["cranium_height"], 200.0)
        self.assertAlmostEqual(lm["jaw_height"], 100.0)

    def test_eye_width_geometry(self):
        lm = anatomy.head_landmarks(300, head_width=250)
        self.assertAlmostEqual(lm["eye_width"], 50.0)
        self.assertAlmostEqual(lm["nose_tip_y"], 150.0 + 75.0)
        self.assertAlmostEqual(lm["mouth_y"], 150.0 + 100.0)
        self.assertAlmostEqual(lm["ear_top_y"], 150.0)
        self.assertAlmostEqual(lm["ear_bottom_y"], 200.0)

    def test_figure_is_eight_heads(self):
        lm = anatomy.figure_landmarks(1600)
        self.assertAlmostEqual(lm["head_unit"], 200.0)
        self.assertAlmostEqual(lm["chin_y"], 200.0)
        self.assertAlmostEqual(lm["navel_y"], 600.0)
        self.assertAlmostEqual(lm["crotch_y"], 800.0)
        self.assertAlmostEqual(lm["feet_y"], 1600.0)

    def test_equilateral_triangle_check(self):
        # A perfect equilateral triangle of side 100.
        left = (0.0, 0.0)
        right = (100.0, 0.0)
        lip = (50.0, 50.0 * math.sqrt(3))
        check = anatomy.triangle_check(left, right, lip)
        self.assertAlmostEqual(check["relative_deviation"], 0.0, places=6)
        self.assertTrue(anatomy.is_well_placed(left, right, lip))
        # A misplaced lip fails.
        bad_lip = (50.0, 20.0)
        self.assertFalse(anatomy.is_well_placed(left, right, bad_lip))

    def test_render_construction_shape_and_ink(self):
        arr = anatomy.render_head_construction(400, 600)
        self.assertEqual(arr.shape, (600, 400, 3))
        self.assertEqual(arr.dtype, np.uint8)
        # White background with dark construction lines present.
        dark = (arr.sum(axis=2) < 300).sum()
        self.assertGreater(dark, 1000)
        self.assertLess(dark, arr.shape[0] * arr.shape[1] // 2)


class DeterministicTests(unittest.TestCase):
    def test_hash_is_stable(self):
        self.assertEqual(deterministic.hash_bytes(b"abc"),
                         deterministic.hash_bytes(b"abc"))
        self.assertEqual(len(deterministic.hash_bytes(b"")), 64)

    def test_hash_json_ignores_key_order(self):
        self.assertEqual(deterministic.hash_json({"a": 1, "b": 2}),
                         deterministic.hash_json({"b": 2, "a": 1}))

    def test_validate_spec_rejects_non_dict(self):
        with self.assertRaises(ValueError):
            deterministic.validate_spec(["not", "a", "dict"])
        with self.assertRaises(ValueError):
            deterministic.validate_spec({"fn": lambda x: x})

    def test_run_job_manifest_and_verify(self):
        def produce(spec, out_dir):
            (Path(out_dir) / "a.txt").write_text("hello")
            (Path(out_dir) / "b.txt").write_text("world")
            return ["a.txt", "b.txt"]

        with tempfile.TemporaryDirectory() as tmp:
            manifest = deterministic.run_job({"job": "demo"}, produce, tmp)
            self.assertEqual(len(manifest["outputs"]), 2)
            self.assertEqual(manifest["outputs"][0]["path"], "a.txt")
            self.assertEqual(manifest["spec_sha256"],
                             deterministic.hash_json({"job": "demo"}))
            self.assertTrue(deterministic.verify_manifest(manifest, tmp))
            # Tamper with an output: verification must fail.
            (Path(tmp) / "a.txt").write_text("tampered")
            self.assertFalse(deterministic.verify_manifest(manifest, tmp))

    def test_run_job_fails_closed(self):
        def bad_produce(spec, out_dir):
            raise RuntimeError("producer blew up")

        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(RuntimeError):
                deterministic.run_job({"job": "bad"}, bad_produce, tmp)


if __name__ == "__main__":
    unittest.main()
