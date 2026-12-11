"""Validate the fixed Geogram Delaunay receipt and optional native code."""
import json
import os
from pathlib import Path
import tempfile
import unittest

from living_pen.workforce_dec5_geogram import geometry, validate

CELLS = [[0, 1, 6], [0, 5, 6], [1, 2, 7], [1, 6, 7], [2, 3, 8],
         [2, 7, 8], [3, 4, 8], [4, 5, 9], [4, 8, 9], [5, 6, 9],
         [6, 7, 10], [6, 9, 10], [7, 8, 10], [8, 9, 10]]


def receipt(cells, version="1.10.0"):
    return json.dumps([version, cells]).encode()


class GeogramProof(unittest.TestCase):
    def test_complete_mesh_and_normalized_edge_output(self):
        strokes = validate(receipt([c[::-1] for c in CELLS[::-1]]))
        self.assertEqual(len(strokes), 24)
        self.assertEqual(strokes[0], [[.14, .51], [.29, .18]])
        self.assertTrue(all(len(x) == 2 and x[0] != x[1] for x in strokes))
        self.assertTrue(all(0 <= v <= 1 for stroke in strokes for pt in stroke for v in pt))

    def test_rejects_wrong_cells_and_wrong_runtime(self):
        self.assertRaises(ValueError, validate, receipt(CELLS[1:] + CELLS[1:2]))
        self.assertRaises(ValueError, validate, receipt(CELLS[1:] + [[0, 1, 7]]))
        self.assertRaises(ValueError, validate, receipt(CELLS, "CGAL"))

    def test_no_profile_not_qualified(self):
        with tempfile.TemporaryDirectory() as p:
            self.assertRaises(FileNotFoundError, geometry, "Geogram", p, Path(p))

    @unittest.skipUnless(os.environ.get("LIVING_PEN_DEC5_GEOGRAM_PROFILES"), "optional native Geogram")
    def test_native_projection_geometry(self):
        with tempfile.TemporaryDirectory() as p:
            profile = Path(os.environ["LIVING_PEN_DEC5_GEOGRAM_PROFILES"])
            strokes, proof = geometry("Geogram", p, profile)
        self.assertEqual(strokes, validate(receipt(CELLS)))
        self.assertTrue(proof["native"])
        self.assertFalse(proof["fallback"])
        self.assertEqual(proof["triangles"], 14)
        self.assertEqual(proof["edges"], 24)


if __name__ == "__main__":
    unittest.main()
