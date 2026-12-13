"""Stages 3-6, real parts: paper, wet media + Kubelka-Munk, inverse painting, ARAP mesh animation, stroke plan.

Synthetic inputs only; numpy + Pillow (the optical-flow check skips without OpenCV).
"""
import math
import unittest

import numpy as np
from PIL import Image, ImageDraw

from living_pen import animate, inverse, media, paper, plan


class PaperTest(unittest.TestCase):
    def test_deterministic_maps_in_range_and_presets_differ(self):
        a = paper.make_paper(96, 64, "cold_press", seed=4)
        b = paper.make_paper(96, 64, "cold_press", seed=4)
        for k in ("height", "absorb", "fibre"):
            self.assertEqual(a[k].shape, (64, 96))
            self.assertTrue(np.array_equal(a[k], b[k]))
            self.assertGreaterEqual(float(a[k].min()), 0.0)
            self.assertLessEqual(float(a[k].max()), 1.0)
        rice = paper.make_paper(96, 64, "rice", seed=4)
        self.assertGreater(float(rice["absorb"].mean()), float(a["absorb"].mean()))
        self.assertEqual(paper.shade(a).shape, (64, 96, 3))
        with self.assertRaises(KeyError):
            paper.make_paper(8, 8, "nope")


class KubelkaMunkTest(unittest.TestCase):
    def test_layer_limits(self):
        Rg = 0.9
        thin = media.km_layer(0.86, 0.005, 1e-6, Rg)
        self.assertAlmostEqual(float(thin), Rg, places=3)                  # no paint: the paper shows
        a = 1 + 0.86 / 0.005
        Rinf = a - math.sqrt(a * a - 1)
        self.assertAlmostEqual(float(media.km_layer(0.86, 0.005, 1e4, Rg)), Rinf, places=4)   # opaque limit
        r = [float(media.km_layer(0.5, 0.2, x, Rg)) for x in (0.1, 0.5, 2.0)]
        self.assertTrue(r[0] > r[1] > r[2])                              # thicker = darker
        ultramarine = media.km_layer(*media.PIGMENTS["french_ultramarine"], 1.0, np.array([.9, .9, .9]))
        self.assertGreater(ultramarine[2], ultramarine[0])               # blue stays blue
        K, S, tot = media.km_mix({"cadmium_yellow": 1, "cerulean_blue": 1})
        g = media.km_layer(K, S, 1.0, np.array([.9, .9, .9]))
        self.assertGreater(g[1], g[2])                                   # yellow + blue leans green over blue


class WetMediaTest(unittest.TestCase):
    def _wash(self, preset):
        p = paper.make_paper(128, 128, preset, seed=1)
        s = media.State(p)
        n = s.stroke([(64, 64)], 26, "quinacridone_rose", 0.6)
        s.run(400).dry()
        return p, s, n

    def test_mass_kept_edges_darker_granulation(self):
        p, s, n = self._wash("cold_press")
        d = s.dep["quinacridone_rose"]
        self.assertAlmostEqual(float(d.sum()), 0.6 * n, places=3)        # pigment is conserved
        self.assertGreater(media.edge_darkening(d, d > 1e-3), 1.2)       # coffee-ring rim
        yy, xx = np.mgrid[0:128, 0:128]
        inner = (xx - 64) ** 2 + (yy - 64) ** 2 < 18 ** 2                 # away from the rim
        hgt = p["height"][inner]
        low, high = d[inner][hgt < np.median(hgt)], d[inner][hgt >= np.median(hgt)]
        self.assertGreater(low.mean(), 1.05 * high.mean())               # settles in the valleys
        img = s.render()
        self.assertEqual(img.shape, (128, 128, 3))
        self.assertLess(int(img[64, 64, 1]), 200)                        # rose: green absorbed
        self.assertFalse(s.wet.any())

    def test_absorbent_paper_bleeds_further(self):
        _, s1, _ = self._wash("hot_press")
        _, s2, _ = self._wash("rice")
        a1 = int((s1.thickness() > 1e-3).sum())
        a2 = int((s2.thickness() > 1e-3).sum())
        self.assertGreater(a2, a1)
        with self.assertRaises(KeyError):
            s1.stroke([(1, 1)], 2, "unobtainium")


class InverseTest(unittest.TestCase):
    def test_repaint_lowers_error_coarse_to_fine_and_replays(self):
        im = Image.new("RGB", (96, 72), (240, 230, 210))
        d = ImageDraw.Draw(im)
        d.ellipse([10, 10, 50, 50], fill=(180, 30, 40))
        d.rectangle([55, 20, 90, 65], fill=(30, 60, 150))
        r = inverse.paint(im, radii=(8, 4, 2), seed=3)
        self.assertLess(r["error_after"], r["error_before"] * 0.15)
        self.assertEqual([x["radius"] for x in r["per_layer"]], [8, 4, 2])
        self.assertTrue(all(x["strokes"] > 0 for x in r["per_layer"]))
        again = inverse.paint(im, radii=(8, 4, 2), seed=3)
        self.assertEqual(again["strokes"], r["strokes"])                 # deterministic
        self.assertTrue(np.array_equal(np.asarray(inverse.replay(r["strokes"], im.size)), np.asarray(r["canvas"])))


class ArapTest(unittest.TestCase):
    def setUp(self):
        W, H = 200, 100
        self.img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dr = ImageDraw.Draw(self.img)
        dr.rectangle([20, 40, 180, 60], fill=(200, 60, 60, 255))
        self.mask = np.zeros((H, W), bool)
        self.mask[38:63, 18:183] = True
        self.V, self.T = animate.grid_mesh(W, H, 8, self.mask)
        self.left = np.where(self.V[:, 0] <= 24)[0]
        self.right = np.where(self.V[:, 0] >= 176)[0]
        self.ar = animate.ARAP(self.V, self.T, np.concatenate([self.left, self.right]))

    def test_identity_and_rigid_motion(self):
        tg = self.V[np.concatenate([self.left, self.right])]
        Q = self.ar.solve(tg, 3)
        self.assertLess(float(np.abs(Q - self.V).max()), 1e-6)
        Q2 = self.ar.solve(tg + [15.0, -7.0], 5)                         # pure translation stays rigid
        self.assertLess(self.ar.rigidity(Q2), 1e-6)

    def test_bend_is_more_rigid_than_laplacian_and_renders(self):
        tg = np.concatenate([self.V[self.left], self.V[self.right] + [-30.0, -35.0]])
        naive, arap = self.ar.solve(tg, 0), self.ar.solve(tg, 10)
        self.assertLess(self.ar.rigidity(arap), 0.75 * self.ar.rigidity(naive))
        np.testing.assert_allclose(arap[self.right], self.V[self.right] + [-30.0, -35.0])
        out = animate.warp(self.img, self.V, self.T, arap)
        a = np.asarray(out)[..., 3]
        self.assertGreater(int(a.sum()), 0)
        self.assertGreater(int(a[:30].sum()), 0)                         # the tip went up
        with self.assertRaises(ValueError):
            animate.ARAP(self.V, self.T, [])

    def test_flicker_zero_for_still_frames_and_flow(self):
        frames = [self.img] * 3
        self.assertEqual(animate.flicker(frames), 0.0)
        try:
            import cv2  # noqa: F401
        except ImportError:
            self.skipTest("no OpenCV for flow")
        tex = Image.fromarray(paper.shade(paper.make_paper(200, 100, "cold_press", seed=2), strength=2.0))
        moved = Image.new("RGB", tex.size)
        moved.paste(tex, (3, 0))
        f = animate.flow(tex, moved)
        self.assertAlmostEqual(float(np.median(f[20:80, 30:170, 0])), 3.0, delta=0.6)


class PlanTest(unittest.TestCase):
    def test_kind_order_and_shorter_pen_travel(self):
        rng = np.random.default_rng(0)
        strokes = [dict(id=i, kind="outline", points=[(float(x), float(y)), (float(x) + 10, float(y))])
                   for i, (x, y) in enumerate(rng.uniform(0, 400, (30, 2)))]
        strokes.append(dict(id="c", kind="construction", points=[(5.0, 5.0), (300.0, 300.0)]))
        strokes.append(dict(id="f", kind="fill", points=[(50.0, 50.0), (60.0, 60.0)]))
        o = plan.order(strokes)
        self.assertEqual(o[0]["id"], "c")
        self.assertEqual(o[-1]["id"], "f")
        self.assertEqual(sorted(str(s["id"]) for s in o), sorted(str(s["id"]) for s in strokes))
        self.assertLess(plan.travel(o), 0.6 * plan.travel(strokes))

    def test_rtl_writing_keeps_direction_and_timeline(self):
        words = [dict(id="w1", points=[(300.0, 50.0), (250.0, 50.0)]), dict(id="w2", points=[(200.0, 50.0), (150.0, 50.0)]),
                 dict(id="w0", points=[(390.0, 50.0), (340.0, 50.0)])]
        o = plan.order(words, mode="rtl")
        self.assertEqual([s["id"] for s in o], ["w0", "w1", "w2"])
        self.assertFalse(any(s.get("reversed") for s in o))
        t = plan.timeline(o, speed=100, pen_up_speed=1000, lift=0.1)
        self.assertEqual(t[0]["start"], 0.0)
        self.assertAlmostEqual(t[0]["end"], 0.5)
        self.assertAlmostEqual(t[1]["start"], 0.5 + 0.1 + 40 / 1000)
        self.assertTrue(all(a["end"] <= b["start"] for a, b in zip(t, t[1:])))


if __name__ == "__main__":
    unittest.main()
