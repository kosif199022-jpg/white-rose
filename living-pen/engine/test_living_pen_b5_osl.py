"""Native OSL qualification must produce verified float geometry and PNG."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from living_pen import workforce_b5_osl as osl, workforce_proof as proof


class OslNative(unittest.TestCase):
    def test_requires_isolated_osl_profile(self):
        with TemporaryDirectory() as d:
            with self.assertRaises(FileNotFoundError):
                osl.geometry("OSL", Path(d), None)

    @unittest.skipUnless(os.environ.get("LIVING_PEN_OSL_PROFILE"), "OSL profile not selected")
    def test_osl_only_passes_native_render_and_checked_coordinates(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            points, meta = osl.geometry("OSL", root, os.environ["LIVING_PEN_OSL_PROFILE"])
            self.assertEqual(meta["executed"], "OSL")
            self.assertFalse(meta["fallback"])
            self.assertEqual(len(points), 17)
            self.assertAlmostEqual(points[0][0], .10, places=4)
            self.assertAlmostEqual(points[-1][0], .90, places=4)
            self.assertEqual(proof.write_png(proof.plan_points(points), root/"osl.png")["height"], 256)
