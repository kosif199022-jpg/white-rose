"""Glazes, pressure projection, Igarashi solver, bone-heat skinning and curved inverse strokes.

Synthetic inputs only; numpy + Pillow.
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from living_pen import animate, glaze, inverse, media, paper, skin, wetflow


class GlazeTest(unittest.TestCase):
    def test_one_layer_matches_km_and_composition_is_associative(self):
        Rg = np.array([.9, .85, .8])
        K, S = media.PIGMENTS["french_ultramarine"]
        for x in (1e-6, .3, 2.0, 50.0):
            np.testing.assert_allclose(glaze.over_ground(glaze.km_rt(K, S, x), Rg), media.km_layer(K, S, x, Rg),
                                       atol=1e-12)
        a, b, c = (glaze.km_rt(*media.PIGMENTS[n], t) for n, t in
                   (("quinacridone_rose", .5), ("cerulean_blue", 1.0), ("cadmium_yellow", .8)))
        np.testing.assert_allclose(np.array(glaze.compose(a, glaze.compose(b, c))),
                                   np.array(glaze.compose(glaze.compose(a, b), c)), atol=1e-12)
        np.testing.assert_allclose(glaze.over_ground(glaze.compose(b, c), Rg),
                                   glaze.over_ground(b, glaze.over_ground(c, Rg)), atol=1e-12)
        empty = glaze.km_rt(K, S, 0.0)
        np.testing.assert_allclose(glaze.over_ground(empty, Rg), Rg, atol=1e-9)   # no paint, no change

    def test_glazes_mix_optically_and_order_matters(self):
        w = np.array([.95, .95, .95])
        y = glaze.km_rt(*media.PIGMENTS["cadmium_yellow"], 1.0)
        b = glaze.km_rt(*media.PIGMENTS["cerulean_blue"], 1.0)
        green = glaze.over_ground(b, glaze.over_ground(y, w))
        self.assertGreater(green[1], green[0])                            # blue over yellow reads green
        self.assertGreater(green[1], green[2])
        other = glaze.over_ground(y, glaze.over_ground(b, w))
        self.assertGreater(float(np.abs(green - other).max()), 0.01)     # the order changes the colour

    def test_stack_of_washes_and_program(self):
        p = paper.make_paper(80, 60, "hot_press", seed=2)
        st = glaze.Stack(p)
        a = wetflow.FlowState(p)
        a.stroke([(30, 30)], 18, "cadmium_yellow", 0.6)
        a.run(600)
        st.add(a)
        b = wetflow.FlowState(p)
        b.stroke([(50, 30)], 18, "cerulean_blue", 0.6)
        b.run(600)
        st.add(b)
        img = st.render()
        self.assertEqual(img.shape, (60, 80, 3))
        yellow, both, blue = img[30, 22].astype(int), img[30, 40].astype(int), img[30, 60].astype(int)
        self.assertGreater(yellow[0], yellow[2])
        self.assertGreater(blue[2], blue[0])
        self.assertGreater(both[1], both[0])                               # the overlap is green
        spec = {"width": 80, "height": 60, "seed": 2, "paper": "hot_press",
                "ops": [{"op": "stroke", "points": [[30, 30]], "radius": 18, "pigment": "cadmium_yellow", "amount": 0.6},
                        {"op": "run", "steps": 600}, {"op": "glaze", "name": "yellow"},
                        {"op": "stroke", "points": [[50, 30]], "radius": 18, "pigment": "cerulean_blue", "amount": 0.6},
                        {"op": "run", "steps": 600}]}
        out, rep = wetflow.render_program(spec)
        self.assertEqual(rep["glazes"], 2)
        self.assertEqual(rep["layers"][0], "yellow")
        self.assertTrue(np.array_equal(out, img))                          # same as the stack built by hand


class PressureProjectionTest(unittest.TestCase):
    def test_projection_relaxes_divergence_and_keeps_mass(self):
        div = {}
        for it in (0, 40):
            s = wetflow.FlowState(paper.make_paper(64, 64, "cold_press", seed=1), pressure_iters=it, tilt=(0.01, 0))
            s.stroke([(32, 32)], 20, "cerulean_blue", 0.5)
            total = s.pigment_total()
            for _ in range(4):
                s.step()
            div[it] = s.divergence()
            self.assertAlmostEqual(s.pigment_total(), total, places=6)
            self.assertGreaterEqual(float(s.water.min()), 0.0)
        self.assertLess(div[40], 0.05 * div[0])


def _bar_mesh():
    W, H = 200, 100
    mask = np.zeros((H, W), bool)
    mask[38:63, 18:183] = True
    V, T = animate.grid_mesh(W, H, 8, mask)
    left = np.where(V[:, 0] <= 24)[0]
    right = np.where(V[:, 0] >= 176)[0]
    return V, T, left, right


class IgarashiTest(unittest.TestCase):
    def test_identity_rigid_and_more_rigid_than_arap(self):
        V, T, left, right = _bar_mesh()
        h = np.concatenate([left, right])
        ig = animate.Igarashi(V, T, h)
        self.assertLess(float(np.abs(ig.solve(V[h]) - V).max()), 1e-8)
        self.assertLess(ig.rigidity(ig.solve(V[h] + [15.0, -7.0])), 1e-9)
        c, s_ = np.cos(0.4), np.sin(0.4)
        Rv = (V - 100) @ np.array([[c, s_], [-s_, c]]) + 100                # whole shape turned: stays rigid
        self.assertLess(ig.rigidity(ig.solve(Rv[h])), 1e-8)
        tg = np.concatenate([V[left], V[right] + [-30.0, -35.0]])
        ar = animate.ARAP(V, T, h)
        q = ig.solve(tg)
        np.testing.assert_allclose(q[right], V[right] + [-30.0, -35.0])
        self.assertLess(ig.rigidity(q), ig.rigidity(ig.similarity(tg)))   # step 2 restores the scale
        self.assertLess(ig.rigidity(q), 0.75 * ar.rigidity(ar.solve(tg, 0)))
        self.assertLessEqual(ig.rigidity(q), ar.rigidity(ar.solve(tg, 10)))
        with self.assertRaises(ValueError):
            animate.Igarashi(V, T, [])


class SkinTest(unittest.TestCase):
    BONES = [dict(name="upper", parent=None, head=(15, 40), tail=(110, 40)),
             dict(name="fore", parent="upper", head=(110, 40), tail=(205, 40))]

    def setUp(self):
        mask = np.zeros((80, 220), bool)
        mask[28:53, 10:211] = True
        self.V, self.T = animate.grid_mesh(220, 80, 6, mask)
        self.sk = skin.Skin(self.V, self.T, self.BONES)
        self.meter = animate.Igarashi(self.V, self.T, [0])

    def test_weights_rest_pose_and_rigid_root(self):
        W = self.sk.W
        self.assertGreaterEqual(float(W.min()), 0.0)
        np.testing.assert_allclose(W.sum(1), 1.0, atol=1e-12)
        self.assertLess(float(W[self.V[:, 0] < 60, 1].max()), 0.01)       # the forearm does not pull the shoulder
        self.assertLess(float(np.abs(self.sk.deform({}) - self.V).max()), 1e-9)
        q = self.sk.deform({"upper": 0.5}, root_offset=(5, 3))            # whole arm turned and moved
        self.assertLess(self.meter.rigidity(q), 1e-9)

    def test_bend_follows_bones_and_refine_is_more_rigid(self):
        pose = {"fore": -1.2}
        q = self.sk.deform(pose)
        tip = np.where(self.V[:, 0] >= 200)[0]
        root = np.where(self.V[:, 0] <= 20)[0]
        M = skin.pose_matrices(self.BONES, pose)[1]
        want = (np.column_stack([self.V[tip], np.ones(len(tip))]) @ M.T)[:, :2]
        self.assertLess(float(np.abs(q[tip] - want).max()), 0.01)
        self.assertLess(float(np.abs(q[root] - self.V[root]).max()), 0.01)
        head, tail = self.sk.bone_points(pose)[1]
        self.assertAlmostEqual(head[0], 110.0)
        self.assertLess(tail[1], 40.0 - 50)                                # the forearm points up now
        qr = self.sk.deform(pose, refine=True)
        self.assertLess(self.meter.rigidity(qr), self.meter.rigidity(q))
        img = Image.new("RGBA", (220, 80), (0, 0, 0, 0))
        ImageDraw.Draw(img).rectangle([12, 30, 208, 50], fill=(60, 60, 200, 255))
        out = np.asarray(animate.warp(img, self.V, self.T, qr))[..., 3]
        self.assertGreater(int(out[:20].sum()), 0)                         # paint moved up with the forearm

    def test_bad_skeletons(self):
        for bones in ([], [dict(name="a", parent="b", head=(0, 0), tail=(1, 0))],
                      [dict(name="a", head=(0, 0), tail=(1, 0)), dict(name="a", head=(1, 0), tail=(2, 0))]):
            with self.assertRaises(ValueError):
                skin.Skin(self.V, self.T, bones)
        with self.assertRaises(ValueError):
            self.sk.deform({"tail": 1.0})


class SkinCliTest(unittest.TestCase):
    def test_pose_example_picture(self):
        engine = Path(__file__).resolve().parent
        spec = engine.parent / "examples" / "skin" / "arm_pose.json"
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "arm.png"
            cmd = [sys.executable, str(engine / "rose.py"), "pen", "skin", str(spec), "--out", str(out), "--approve-write"]
            r = subprocess.run(cmd, cwd=engine, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            rec = json.loads(r.stdout.strip().splitlines()[-1])
            self.assertEqual(rec["skin"]["bones"], ["upper", "fore", "hand"])
            self.assertLess(rec["skin"]["rigidity"], 0.05)
            img = np.asarray(Image.open(out).convert("RGB")).astype(int)
            self.assertEqual(img.shape, (260, 400, 3))
            painted = img.sum(-1) < 700
            ys, xs = np.nonzero(painted[:, 230:])
            self.assertGreater(len(ys), 0)
            self.assertLess(ys.mean(), 110)                                  # the hand end is raised (rest: y=130)


class CurvedStrokeTest(unittest.TestCase):
    def test_curved_strokes_bend_lower_error_and_replay(self):
        im = Image.new("RGB", (120, 90), (240, 230, 210))
        d = ImageDraw.Draw(im)
        for r, c in ((40, (30, 60, 150)), (28, (200, 180, 60)), (16, (180, 30, 40))):
            d.ellipse([60 - r, 45 - r, 60 + r, 45 + r], fill=c)
        r = inverse.paint(im, radii=(8, 4, 2), seed=3, curved=True)
        self.assertIn("curved", r["method"])
        self.assertLess(r["error_after"], r["error_before"] * 0.15)
        long_ones = [s for s in r["strokes"] if len(s["points"]) >= 4]
        self.assertGreater(len(long_ones), 20)
        turned = 0
        for s in long_ones:                                               # direction changes along the stroke
            p = np.array(s["points"])
            v = np.diff(p, axis=0)
            ang = np.arctan2(v[:, 1], v[:, 0])
            turned += float(np.abs(np.angle(np.exp(1j * (ang[-1] - ang[0]))))) > 0.2
        self.assertGreater(turned, 5)
        again = inverse.paint(im, radii=(8, 4, 2), seed=3, curved=True)
        self.assertEqual(again["strokes"], r["strokes"])
        self.assertTrue(np.array_equal(np.asarray(inverse.replay(r["strokes"], im.size)), np.asarray(r["canvas"])))


if __name__ == "__main__":
    unittest.main()
