"""Check the native Geometry Central layout contract and independent raster handoff."""
import json
import os
from pathlib import Path
import tempfile
import unittest

from living_pen import workforce_dec6_geometry as worker
from living_pen.workforce_proof import plan_strokes, write_png


class GeometryCentralProof(unittest.TestCase):
    def test_normalized_edges_match_cartesian_fixture(self):
        paths = worker.validate(json.dumps(worker.EXPECTED).encode())
        self.assertEqual(len(paths), 7)
        self.assertEqual(paths[-1], [[0.48,0.83],[0.78,0.77]])
        self.assertEqual(len({tuple(p) for s in paths for p in s}), 5)

    def test_bad_receipts_do_not_qualify(self):
        for raw in (b'null', b'[[48,83],[52,30],[78,77]]',
                    b'[[48,83],[52,10],[NaN,77]]', b' ' * 300):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                worker.validate(raw)

    def test_missing_profile_does_not_qualify(self):
        with tempfile.TemporaryDirectory() as p, self.assertRaises(FileNotFoundError):
            worker.geometry("Geometry Central", p, p)

    @unittest.skipUnless(os.environ.get("LIVING_PEN_DEC6_GEOMETRY_PROFILES"), "optional native Geometry Central")
    def test_compiled_upstream_layout_renders_with_living_pen(self):
        with tempfile.TemporaryDirectory() as p:
            paths, meta = worker.geometry("Geometry Central", p,
                                          os.environ["LIVING_PEN_DEC6_GEOMETRY_PROFILES"])
            art = write_png(plan_strokes(paths),Path(p)/"geometry-central.png")
        self.assertTrue(meta["native"])
        self.assertFalse(meta["fallback"])
        self.assertEqual(meta["edges"], 7)
        self.assertEqual((art["width"],art["height"]),(256,256))
        self.assertEqual(len(art["artifact_sha256"]),64)


if __name__ == "__main__":
    unittest.main()
