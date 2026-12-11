"""Contract checks for batch-7 native routes (Dart, Factor, Ezhil)."""
from fractions import Fraction
from pathlib import Path
import tempfile
import unittest

from living_pen import workforce_dec4_batch6 as b6, workforce_dec4_batch7 as b7, workforce_proof


def leaf(marker):
    rows = [marker]
    for ctrl in b6.CS_CURVES:
        rows += ["P %d %d" % b6._casteljau(ctrl, Fraction(i, 32)) for i in range(33)] + ["END"]
    return ("\n".join(rows) + "\n").encode()


class Batch7Tests(unittest.TestCase):
    def test_registered(self):
        rows = {r["name"]: r for r in workforce_proof.inventory()["entries"]}
        for name in b7.NAMES:
            self.assertTrue(rows[name]["registered_probe"], name)

    def test_shared_exact_oracle_per_marker(self):
        for marker in ("LIVING-PEN-DART-1", "LIVING-PEN-FACTOR-1", "LIVING-PEN-EZHIL-1"):
            self.assertEqual(len(b6.validate_leaf(leaf(marker), marker, "x")), 2)
            with self.assertRaises(ValueError):
                b6.validate_leaf(leaf(marker), "LIVING-PEN-OTHER-1", "x")
        with self.assertRaises(ValueError):
            b6.validate_leaf(leaf("M").replace(b"P 8800 7600", b"P 8800 7601", 1), "M", "x")

    def test_sources_embed_the_same_control_points(self):
        for src in (b7.DART_SOURCE, b7.FACTOR_SOURCE, b7.EZHIL_SOURCE):
            flat = " ".join(src.replace(",", " ").split())
            for ctrl in b6.CS_CURVES:
                self.assertIn(" ".join(map(str, ctrl)), flat)

    def test_missing_profile_is_unavailable(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in b7.NAMES:
                with self.subTest(name=name), self.assertRaises(FileNotFoundError):
                    b7.geometry(name, Path(tmp), tmp)
            with self.assertRaises(FileNotFoundError):
                b7.geometry("Dart", Path(tmp), None)


if __name__ == "__main__":
    unittest.main()
