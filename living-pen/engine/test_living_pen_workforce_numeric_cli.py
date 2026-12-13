from pathlib import Path
import hashlib
import os
import tempfile
import unittest

from living_pen import workforce_extras, workforce_numeric_cli as workers, workforce_proof


class NativeNumericCLITests(unittest.TestCase):
    def test_missing_runtimes_never_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in workers.NUMERIC_CLI_PROBES:
                with self.subTest(name=name), self.assertRaises(FileNotFoundError):
                    workers.geometry(name, Path(tmp), Path(tmp))

    @unittest.skipUnless(os.environ.get("LIVING_PEN_TEST_NUMERIC_PROFILES"),
                         "isolated numeric profiles not provided")
    def test_original_programs_through_renderer(self):
        profiles = Path(os.environ["LIVING_PEN_TEST_NUMERIC_PROFILES"])
        with tempfile.TemporaryDirectory() as tmp:
            for i, name in enumerate(workers.NUMERIC_CLI_PROBES):
                with self.subTest(name=name):
                    root = Path(tmp) / str(i)
                    root.mkdir()
                    points, version = workers.geometry(name, root, profiles)
                    scene = workforce_proof.plan_points(workforce_extras.verify_curve(points))
                    png = root / "proof.png"
                    proof = workforce_proof.write_png(scene, png)
                    self.assertEqual(version, workers.PINS[name][1])
                    self.assertEqual(proof["artifact_sha256"], hashlib.sha256(png.read_bytes()).hexdigest())
