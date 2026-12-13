import os
from pathlib import Path
import tempfile
import unittest

from living_pen import workforce_dec4_regional as regional, workforce_proof as proof


class OpenHSPTests(unittest.TestCase):
    def test_profile_required(self):
        with self.assertRaises(FileNotFoundError):
            regional.geometry("OpenHSP", None, None)

    def test_rejects_false_point(self):
        rows = [regional.MARKER] + [
            f"P {1200 + 7600*i//32} {2736 + 19*(i-16)**2}" for i in range(33)
        ]
        data = "\n".join(rows).encode()
        self.assertEqual(regional.validate(data)[16], [0.5, 0.2736])
        with self.assertRaises(ValueError):
            regional.validate(data.replace(b"P 5000 2736", b"P 5000 2737"))

    @unittest.skipUnless(os.environ.get("LIVING_PEN_TEST_OPENHSP"), "optional OpenHSP runtime")
    def test_native_geometry_reaches_pen(self):
        with tempfile.TemporaryDirectory() as d:
            points, meta = regional.geometry("OpenHSP", d, os.environ["LIVING_PEN_TEST_OPENHSP"])
            receipt = proof.write_png(proof.plan_points(points), Path(d) / "openhsp.png")
        self.assertEqual(meta["executed"], "OpenHSP")
        self.assertFalse(meta["fallback"])
        self.assertTrue(meta["native"])
        self.assertEqual(len(points), 33)
        self.assertEqual(len(receipt["artifact_sha256"]), 64)
