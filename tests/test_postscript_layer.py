from hashlib import sha256
from math import cos, radians, sin
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from white_rose.language_layers import ROOT, _runtime, make_scene


def scene(seed):
    return {"width":180,"height":320,"layers":[{"seed":seed,"language":"postscript","window":[.1,.9]}]}


class PostScriptLayer(unittest.TestCase):
    def test_only_bundled_source_is_allowed_and_missing_runtime_is_explicit(self):
        with tempfile.TemporaryDirectory() as temp:
            job=scene(8)
            job["layers"][0]["file"]="external.eps"
            with patch("white_rose.language_layers._run") as run:
                with self.assertRaisesRegex(ValueError,"language layers need"):
                    make_scene(job,temp)
                run.assert_not_called()
                with patch("white_rose.language_layers._runtime",return_value=None):
                    with self.assertRaisesRegex(ValueError,"missing runtime for postscript"):
                        make_scene(scene(8),temp)
                    run.assert_not_called()

    @unittest.skipUnless(_runtime("postscript","gs"),"requires trusted Ghostscript 10+")
    def test_native_guilloche_matches_independent_polar_oracle_and_is_timed(self):
        with tempfile.TemporaryDirectory() as temp:
            digests=set()
            for seed in [0,18,169,2**31-1]:
                drawing,proof=make_scene(scene(seed),temp)
                self.assertEqual(len(drawing["strokes"]),14)
                self.assertEqual(proof[0]["geometry_points"],854)
                self.assertEqual(proof[0]["window"],[.1,.9])
                self.assertEqual(proof[0]["worker_sha256"],sha256(Path(ROOT/"guilloche.ps").read_bytes()).hexdigest())
                self.assertTrue(proof[0]["runtime"].startswith("Ghostscript "))
                for k,stroke in enumerate(drawing["strokes"]):
                    points=stroke["points"]
                    self.assertEqual(points[0],points[-1])
                    self.assertEqual(len(points),61)
                    self.assertAlmostEqual(stroke["start"],.1+k*.044*.8)
                    for j,(x,y) in enumerate(points):
                        a=radians(j*6)
                        az=radians(k*8+(seed%17)*7)
                        r=12+k*4.45+(4+(seed%7)*.45)*sin(6*a+az)+.85*cos(12*a+2*az)
                        self.assertAlmostEqual(x,90+r*cos(a),delta=.001)
                        self.assertAlmostEqual(y,153+1.08*r*sin(a),delta=.001)
                digests.add(proof[0]["stroke_sha256"])
            self.assertEqual(len(digests),4)
