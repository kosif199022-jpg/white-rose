"""Fail-closed checks and an opt-in test of the real shader adapter."""
import os
import tempfile
import unittest
from pathlib import Path

from living_pen import workforce_shader_native as shader
from living_pen import workforce_proof as proof


class ShaderNative(unittest.TestCase):
    def test_unprovisioned_and_unknown_are_not_verified(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(FileNotFoundError):
                shader.geometry("WGSL", Path(d), None)
            with self.assertRaises(ValueError):
                shader.geometry("unsupported", Path(d), None)

    def test_rejects_faked_or_nonfinite_output(self):
        for points in ([[0.0, 0.0]] * 17, [[float("nan"), 12.0]] * 17, [[10.0, 12.0]]):
            with self.assertRaises(ValueError):
                shader.verify_curve(points)

    @unittest.skipUnless(os.environ.get("LIVING_PEN_SHADER_PROFILE"), "native shader profile not selected")
    def test_shader_round_trip_renders_a_png(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            points, meta = shader.geometry("WGSL", root, os.environ["LIVING_PEN_SHADER_PROFILE"])
            self.assertEqual(len(points), 17)
            self.assertEqual(points[0], [.10, .12])
            self.assertEqual(points[-1], [.90, .12])
            self.assertEqual(meta["executed"], "WGSL")
            self.assertFalse(meta["fallback"])
            receipt = proof.write_png(proof.plan_points(points), root/"wgsl.png")
            self.assertEqual(receipt["width"], 256)

    @unittest.skipUnless(os.environ.get("LIVING_PEN_HLSL_PROFILE"), "HLSL compiler profile not selected")
    def test_hlsl_dispatch_renders_compiled_spirv(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            points, meta = shader.geometry("HLSL", root, os.environ["LIVING_PEN_HLSL_PROFILE"])
            self.assertEqual(points[0], [.10, .12])
            self.assertEqual(points[-1], [.90, .12])
            self.assertEqual(meta["executed"], "HLSL")
            self.assertEqual(meta["compiler"], "glslang 15.2.0")
            self.assertEqual(len(meta["program_sha256"]), 64)
            self.assertFalse(meta["fallback"])
            out = proof.write_png(proof.plan_points(points), root/"hlsl.png")
            self.assertGreater((root/"hlsl.png").stat().st_size, 0)
            self.assertEqual(out["height"], 256)
