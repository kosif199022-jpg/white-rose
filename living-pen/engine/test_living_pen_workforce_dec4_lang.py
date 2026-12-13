"""Optional native proof and portable refusal/rejection tests."""
import os
from pathlib import Path
import tempfile
import unittest

from living_pen import workforce_dec4_lang as native, workforce_proof as proof


class RakuTests(unittest.TestCase):
    def test_missing_profile(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(FileNotFoundError):
                native.geometry("Raku", d, d)

    def test_malformed_geometry_does_not_count(self):
        for raw in [b"null", b"[" + b",".join([b"[12000,69000]"]*33) + b"]"]:
            with self.assertRaises(ValueError):
                native.validate(raw)

    @unittest.skipUnless(os.environ.get("LIVING_PEN_TEST_RAKU"), "optional Rakudo profile")
    def test_native_raku_geometry_reaches_pen(self):
        with tempfile.TemporaryDirectory() as d:
            points, meta = native.geometry("Raku", d, os.environ["LIVING_PEN_TEST_RAKU"])
            receipt = proof.write_png(proof.plan_points(points), Path(d) / "raku.png")
            self.assertEqual(points[0], points[-1])
            self.assertEqual(meta["executed"], "Raku")
            self.assertFalse(meta["fallback"])
            self.assertEqual(len(receipt["artifact_sha256"]), 64)


class ValaTests(unittest.TestCase):
    def test_missing_profile_and_fake_geometry(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(FileNotFoundError):
                native.geometry("Vala", d, d)
        with self.assertRaisesRegex(ValueError, "Chebyshev"):
            native.validate_vala(b"[" + b",".join([b"[86000,50000]"]*65) + b"]")

    @unittest.skipUnless(os.environ.get("LIVING_PEN_TEST_VALA"), "optional Vala profile")
    def test_native_vala_geometry_reaches_pen(self):
        with tempfile.TemporaryDirectory() as d:
            points, meta = native.geometry("Vala", d, os.environ["LIVING_PEN_TEST_VALA"])
            receipt = proof.write_png(proof.plan_points(points), Path(d) / "vala.png")
            self.assertEqual(points[0], points[-1])
            self.assertEqual(len(points), 65)
            self.assertEqual(meta["executed"], "Vala")
            self.assertFalse(meta["fallback"])
            self.assertEqual(len(receipt["artifact_sha256"]), 64)
