import os
from pathlib import Path
import tempfile
import unittest

from living_pen import workforce_b5_geometry as native, workforce_proof as proof


class GeometryTests(unittest.TestCase):
    def test_profile_required(self):
        for name in native.NAMES:
            with self.subTest(name=name), self.assertRaises(FileNotFoundError):
                native.geometry(name,None,None)

    @unittest.skipUnless(os.environ.get("LIVING_PEN_TEST_B5_GEOMETRY"), "optional native geometry profile")
    def test_native_geometry_reaches_pen(self):
        for name in native.NAMES:
            with self.subTest(name=name), tempfile.TemporaryDirectory() as d:
                pts, meta=native.geometry(name, d, os.environ["LIVING_PEN_TEST_B5_GEOMETRY"])
                receipt=proof.write_png(proof.plan_points(pts),Path(d)/"drawing.png")
                self.assertEqual(meta["executed"],name)
                self.assertFalse(meta["fallback"])
                print(name,receipt["artifact_sha256"])
