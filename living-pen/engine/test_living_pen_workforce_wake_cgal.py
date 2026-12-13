import json
import os
from pathlib import Path
import tempfile
import unittest

from living_pen import workforce_proof as proof, workforce_wake_cgal as native


class CGALTests(unittest.TestCase):
    def test_profile_required(self):
        with self.assertRaises(FileNotFoundError):
            native.geometry("CGAL", None, None)

    def test_geometry_oracle(self):
        hull = [(16, 56), (37, 20), (65, 16), (84, 30), (78, 64), (47, 84)]
        pack = lambda points: json.dumps(["6.0.1", points]).encode()
        points = native.validate(pack(hull[2:] + hull[:2]))
        self.assertEqual(points[0], points[-1])
        with self.assertRaises(ValueError):
            native.validate(pack(hull[::-1]))
        with self.assertRaises(ValueError):
            native.validate(pack(hull + [hull[0]]))
        with self.assertRaises(ValueError):
            native.validate(pack(hull[:-1] + [(50, 50)]))

    @unittest.skipUnless(os.environ.get("LIVING_PEN_TEST_WAKE_CGAL"), "optional native CGAL profile")
    def test_native_geometry_reaches_pen(self):
        with tempfile.TemporaryDirectory() as d:
            points, meta = native.geometry("CGAL", d, os.environ["LIVING_PEN_TEST_WAKE_CGAL"])
            receipt = proof.write_png(proof.plan_points(points), Path(d) / "cgal.png")
            self.assertEqual(meta["executed"], "CGAL")
            self.assertFalse(meta["fallback"])
            self.assertEqual(len(points), 7)
            self.assertEqual(len(receipt["artifact_sha256"]), 64)
