"""Fixed Enoki geometry oracle; optional end-to-end native proof."""
import json
import math
import os
import tempfile
import unittest
from pathlib import Path

from living_pen.workforce_dec5_enoki import REVISION, geometry, validate


def fixture():
    points = []
    for i in range(65):
        t = 2 * math.pi * i / 64 + math.pi / 12
        r = .30 + .105 * math.cos(6 * t)
        points.append([.50 + r * math.cos(t), .50 + .88 * r * math.sin(t)])
    return points


class EnokiProof(unittest.TestCase):
    def test_expected_native_curve(self):
        expected = fixture()
        self.assertEqual(validate(json.dumps([REVISION, expected]).encode()), expected)
        self.assertAlmostEqual(expected[0][0], expected[-1][0])
        self.assertAlmostEqual(expected[0][1], expected[-1][1])

    def test_rejects_fallback_and_tampering(self):
        expected = fixture()
        self.assertRaises(ValueError, validate, json.dumps(["Dr.Jit", expected]).encode())
        self.assertRaises(ValueError, validate, json.dumps([REVISION, expected[:-1]]).encode())
        expected[28][0] += .01
        self.assertRaises(ValueError, validate, json.dumps([REVISION, expected]).encode())
        expected[28][0] = float("nan")
        self.assertRaises(ValueError, validate, json.dumps([REVISION, expected]).encode())

    def test_requires_isolated_profile(self):
        with tempfile.TemporaryDirectory() as out:
            self.assertRaises(FileNotFoundError, geometry, "Enoki", out, Path(out))

    @unittest.skipUnless(os.environ.get("LIVING_PEN_DEC5_RENDER_PROFILES"), "optional isolated native runtime")
    def test_native_geometry(self):
        with tempfile.TemporaryDirectory() as out:
            path = Path(os.environ["LIVING_PEN_DEC5_RENDER_PROFILES"])
            points, receipt = geometry("Enoki", out, path)
        self.assertEqual(len(points), 1)
        self.assertEqual(len(points[0]), 65)
        self.assertTrue(receipt["native"])
        self.assertFalse(receipt["fallback"])
        self.assertEqual(receipt["version"], "0.1.0")
        self.assertEqual(len(receipt["geometry_sha256"]), 64)


if __name__ == "__main__":
    unittest.main()
