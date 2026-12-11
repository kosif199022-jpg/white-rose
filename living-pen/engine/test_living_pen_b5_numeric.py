from pathlib import Path
import hashlib
import os
import tempfile
import unittest

from living_pen import workforce_b5_numeric as native, workforce_proof as proof


class NumericProbes(unittest.TestCase):
    def test_oracle_rejects_corrupted_result(self):
        raw = native.oracle()
        raw[1][0] += 1
        with self.assertRaises(ValueError):
            native.validate(raw)

    def test_requires_explicit_profile(self):
        for name in native.NAMES:
            with self.subTest(name=name), self.assertRaises(FileNotFoundError):
                native.geometry(name, Path.cwd(), None)

    @unittest.skipUnless(os.environ.get("LIVING_PEN_B5_NUMERIC"), "isolated runtime unavailable")
    def test_native_samples_render(self):
        for name in native.NAMES:
            with self.subTest(name=name), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                points, meta = native.geometry(name, root, Path(os.environ["LIVING_PEN_B5_NUMERIC"]))
                output = root / "drawing.png"
                receipt = proof.write_png(proof.plan_points(points), output)
                self.assertEqual(meta["executed"], name)
                self.assertFalse(meta["fallback"])
                self.assertEqual(meta["points"], 17)
                self.assertEqual(receipt["artifact_sha256"],
                                 hashlib.sha256(output.read_bytes()).hexdigest())
