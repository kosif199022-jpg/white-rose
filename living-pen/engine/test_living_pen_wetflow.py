"""Stage 3c, real part: shallow-water flow, capillary layer and back-runs (``living_pen.wetflow``).

Synthetic sheets only; numpy + Pillow.
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

from living_pen import paper, wetflow

ENGINE = Path(__file__).resolve().parent
RINGS = [(0, 8), (8, 14), (14, 18), (18, 22), (22, 26), (26, 30), (30, 34)]


def _bloom(rewet, pigment="french_ultramarine", seed=1):
    s = wetflow.FlowState(paper.make_paper(112, 112, "cold_press", seed=seed))
    s.stroke([(56, 56)], 28, pigment, 0.6)
    total = s.pigment_total()
    s.run(160)
    if rewet:
        s.rewet([(56, 56)], 8, 1.5)
    s.run(1500).dry()
    return s, total


class ShallowWaterTest(unittest.TestCase):
    def test_still_water_on_a_flat_sheet_stays_still(self):
        p = paper.make_paper(48, 40, "hot_press", seed=0)
        s = wetflow.FlowState(p, slope=0.0, edge_flow=0.0, absorb_rate=0.0, evaporation=0.0)
        s.stroke([(24, 20)], 1, "sumi_ink", 0.3, mask=np.ones((40, 48), bool))
        s.run(5)
        self.assertLess(s.max_speed(), 1e-12)
        self.assertAlmostEqual(float(s.water.sum()), 40 * 48, places=6)

    def test_tilted_sheet_flows_downhill_and_conserves(self):
        p = paper.make_paper(64, 96, "hot_press", seed=2)
        s = wetflow.FlowState(p, tilt=(0.0, 0.02), slope=0.2, edge_flow=0.0)
        s.stroke([(32, 30)], 1, "burnt_umber", 0.5, water=1.0, mask=_box(96, 64, 20, 40, 8, 56))
        total, water0 = s.pigment_total(), float(s.water.sum())
        y0 = _centroid_y(s.sus["burnt_umber"])
        for k in range(80):
            s.step()
            self.assertGreaterEqual(float(s.water.min()), 0.0)
            self.assertTrue(np.all(s.u[~s.wet] == 0) and np.all(s.v[~s.wet] == 0))  # no flow outside
            if k == 9:
                self.assertGreater(float(s.v[s.wet].mean()), 0.02)       # moving down the slope (+y)
        self.assertLess(s.max_speed(), 0.05)                              # the slosh is damped
        self.assertGreater(_centroid_y(s.water), y0 + 0.4)                # water lies deeper downhill
        self.assertLessEqual(float(s.water.sum()) + float(s.sat.sum()), water0 + 1e-9)
        self.assertAlmostEqual(s.pigment_total(), total, places=6)
        mass = s.sus["burnt_umber"] + s.dep["burnt_umber"]
        self.assertGreater(_centroid_y(mass), y0 + 0.3)                  # pigment went with it


class CapillaryTest(unittest.TestCase):
    def test_absorbent_paper_spreads_further_and_feathers(self):
        areas = {}
        for preset in ("hot_press", "rice"):
            s = wetflow.FlowState(paper.make_paper(96, 96, preset, seed=1))
            n = s.stroke([(48, 48)], 20, "cerulean_blue", 0.5)
            s.run(1500).dry()
            areas[preset] = int((s.thickness() > 1e-3).sum())
            self.assertGreaterEqual(areas[preset], int(0.95 * n))
        self.assertGreater(areas["rice"], 1.1 * areas["hot_press"])


class BloomTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ctrl, cls.t0 = _bloom(False)
        cls.blm, cls.t1 = _bloom(True)

    def test_mass_conserved_and_dry(self):
        for s, t in ((self.ctrl, self.t0), (self.blm, self.t1)):
            self.assertAlmostEqual(s.pigment_total(), t, places=6)
            self.assertFalse(s.wet.any())

    def test_pale_centre_dark_ragged_edge(self):
        c = wetflow.bloom_profile(self.ctrl.dep["french_ultramarine"], (56, 56), RINGS)
        b = wetflow.bloom_profile(self.blm.dep["french_ultramarine"], (56, 56), RINGS)
        self.assertLess(b[0], 0.6 * c[0])                                  # the drop lifted the centre
        self.assertGreater(max(b[i] / c[i] for i in (3, 4, 5)), 1.3)      # and piled it on a front inside the rim
        self.assertGreater(max(b[3:]), 2.0 * b[0])
        img = self.blm.render()
        self.assertEqual(img.shape, (112, 112, 3))
        self.assertGreater(int(img[56, 56].sum()), int(self.ctrl.render()[56, 56].sum()))   # lighter centre

    def test_staining_pigment_lifts_less(self):
        ink, _ = _bloom(True, "sumi_ink")
        ink0, _ = _bloom(False, "sumi_ink")
        lift_ink = wetflow.bloom_profile(ink.dep["sumi_ink"], (56, 56), RINGS)[0] / \
            wetflow.bloom_profile(ink0.dep["sumi_ink"], (56, 56), RINGS)[0]
        c = wetflow.bloom_profile(self.ctrl.dep["french_ultramarine"], (56, 56), RINGS)[0]
        b = wetflow.bloom_profile(self.blm.dep["french_ultramarine"], (56, 56), RINGS)[0]
        self.assertGreater(lift_ink, b / c)


class ProgramTest(unittest.TestCase):
    SPEC = {"width": 72, "height": 56, "seed": 4, "paper": "cold_press",
            "ops": [{"op": "stroke", "points": [[36, 28]], "radius": 14, "pigment": "indian_red", "amount": 0.5},
                    {"op": "run", "steps": 60}, {"op": "rewet", "points": [[36, 28]], "radius": 4, "water": 1.2},
                    {"op": "run", "steps": 600}]}

    def test_deterministic_and_validated(self):
        a, ra = wetflow.render_program(self.SPEC)
        b, rb = wetflow.render_program(self.SPEC)
        self.assertTrue(np.array_equal(a, b))
        self.assertEqual(a.shape, (56, 72, 3))
        self.assertAlmostEqual(ra["pigment"], 0.5 * int(wetflow.FlowState(paper.make_paper(72, 56))
                                                         ._disc_mask([[36, 28]], 14).sum()), places=6)
        for bad in ({**self.SPEC, "ops": [{"op": "explode"}]}, {**self.SPEC, "physics": {"warp": 1}},
                    {**self.SPEC, "width": 4}, {**self.SPEC, "ops": [{"op": "run", "steps": 9000}]}):
            with self.assertRaises(ValueError):
                wetflow.render_program(bad)
        with self.assertRaises(KeyError):
            wetflow.render_program({**self.SPEC, "ops": [{"op": "stroke", "points": [[1, 1]], "pigment": "nope"}]})

    def test_cli_needs_approval_and_writes_once(self):
        with tempfile.TemporaryDirectory() as d:
            spec = Path(d) / "w.json"
            spec.write_text(json.dumps(self.SPEC), encoding="utf-8")
            out = Path(d) / "w.png"
            cmd = [sys.executable, str(ENGINE / "rose.py"), "pen", "watercolor", str(spec), "--out", str(out)]
            r = subprocess.run(cmd, cwd=ENGINE, capture_output=True, text=True)
            self.assertEqual(r.returncode, 3)
            self.assertFalse(out.exists())
            r = subprocess.run(cmd + ["--approve-write"], cwd=ENGINE, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            rec = json.loads(r.stdout.strip().splitlines()[-1])
            self.assertTrue(rec["ok"])
            self.assertEqual(rec["physics"]["wet_cells"], 0)
            self.assertTrue(out.exists())
            r = subprocess.run(cmd + ["--approve-write"], cwd=ENGINE, capture_output=True, text=True)
            self.assertEqual(r.returncode, 1)                               # never overwrites


def _box(h, w, y0, y1, x0, x1):
    m = np.zeros((h, w), bool)
    m[y0:y1, x0:x1] = True
    return m


def _centroid_y(a):
    yy = np.arange(a.shape[0])[:, None]
    return float((a * yy).sum() / a.sum())


if __name__ == "__main__":
    unittest.main()
