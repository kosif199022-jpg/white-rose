"""Tests for fixed additional native compiler geometry workers."""
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from living_pen import workforce_compiler_native as native


class CompilerNativeTests(unittest.TestCase):
    def test_oracle_rejects_tampered_sample(self):
        points = [[3, 71] for _ in range(17)]
        with self.assertRaisesRegex(ValueError, "native compiler geometry"):
            native.parse_geometry(repr(points).encode())

    def test_missing_explicit_profile_is_not_success(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(FileNotFoundError, "trusted"):
                native.geometry("Nim", Path(directory), None)

    def test_unsupported_worker_is_not_dispatched(self):
        with mock.patch.object(native.subprocess, "run") as run:
            with self.assertRaisesRegex(ValueError, "unknown"):
                native.geometry("arbitrary", Path("/tmp"), None)
            run.assert_not_called()

    @unittest.skipUnless(os.environ.get("LIVING_PEN_COMPILER_TEST_PROFILE"),
                         "isolated Nim and D native profiles absent")
    def test_original_compilers_draw_through_living_pen(self):
        from living_pen.workforce_proof import plan_points, write_png
        from PIL import Image
        profile = Path(os.environ["LIVING_PEN_COMPILER_TEST_PROFILE"])
        for name in native.NAMES:
            with self.subTest(name=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                p, meta = native.geometry(name, root, profile)
                png = root/"native.png"
                receipt = write_png(plan_points(p), png)
                self.assertEqual(len(p), 33)
                self.assertEqual(meta["executed"], name)
                self.assertFalse(meta["fallback"])
                self.assertEqual(len(receipt["artifact_sha256"]), 64)
                with Image.open(png) as im:
                    self.assertEqual(im.size, (256, 256))
                    self.assertGreater(len(im.convert("RGB").getcolors(65536)), 1)
