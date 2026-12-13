from pathlib import Path
import hashlib
import os
import tempfile
import unittest

from living_pen import workforce_extras, workforce_numeric_native as workers, workforce_proof


class NativeNumericTests(unittest.TestCase):
    def test_missing_is_not_proof(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in workers.NUMERIC_PROBES:
                with self.subTest(name=name), self.assertRaises(FileNotFoundError):
                    workers.geometry(name, Path(tmp), None)

    def test_unknown_worker_rejected_before_profile_access(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                workers.geometry("unknown", Path(tmp), None)

    @unittest.skipUnless(os.environ.get("LIVING_PEN_TEST_NUMERIC_PROFILES"),
                         "isolated numeric profiles not provided")
    def test_native_curves_through_renderer(self):
        profiles = Path(os.environ["LIVING_PEN_TEST_NUMERIC_PROFILES"])
        with tempfile.TemporaryDirectory() as tmp:
            for i, name in enumerate(workers.NUMERIC_PROBES):
                with self.subTest(name=name):
                    root = Path(tmp) / str(i)
                    root.mkdir()
                    points, version = workers.geometry(name, root, profiles)
                    scene = workforce_proof.plan_points(workforce_extras.verify_curve(points))
                    png = root / "proof.png"
                    report = workforce_proof.write_png(scene, png)
                    self.assertEqual(version, workers.PINS[name][1])
                    self.assertEqual(report["artifact_sha256"], hashlib.sha256(png.read_bytes()).hexdigest())
