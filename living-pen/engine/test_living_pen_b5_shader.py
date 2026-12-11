"""Slang requires its native compiler and checked WebGPU execution."""
import hashlib
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from living_pen import workforce_b5_shader as shader
from living_pen import workforce_proof as proof


class SlangNative(unittest.TestCase):
    def test_unknown_and_missing_profiles_fail_closed(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            with self.assertRaises(ValueError):
                shader.geometry("unsupported", root, None)
            with self.assertRaises(FileNotFoundError):
                shader.geometry("Slang", root, None)

    @unittest.skipUnless(os.environ.get("LIVING_PEN_SLANG_PROFILE"), "Slang profile not selected")
    def test_slang_compiles_dispatches_and_renders(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            points, meta = shader.geometry("Slang", root, os.environ["LIVING_PEN_SLANG_PROFILE"])
            self.assertEqual(len(points), 17)
            self.assertEqual(points[0], [.10, .12])
            self.assertEqual(points[-1], [.90, .12])
            self.assertEqual(meta["executed"], "Slang")
            self.assertEqual(meta["compiler"], "slangc 2026.17.1")
            self.assertFalse(meta["fallback"])
            self.assertEqual(meta["program_sha256"], hashlib.sha256((root/"curve.spv").read_bytes()).hexdigest())
            receipt = proof.write_png(proof.plan_points(points), root/"slang.png")
            self.assertEqual(receipt["width"], 256)
