"""اختبارات محاكاة حبر الفرشاة (white_rose.ink_sim)."""
import hashlib
import io
import json
import math
import os
import unittest

from white_rose import ink_sim as ink
from PIL import Image


def demo_plan():
    plan = ink.ink_sim_plan(
        size=64,
        drops=[{"x": 32, "y": 28, "radius": 5, "amount": 1.0,
                "push_x": 4.0, "push_y": 1.5}],
        strokes=[{"points": [[10, 50], [22, 46], [34, 50], [46, 54]],
                  "radius": 3, "amount": 0.8}],
        steps=20, dt=0.5)
    assert plan["ok"], plan["errors"]
    return plan


def build_demo():
    plan = demo_plan()
    result = ink.ink_sim_solve(plan)
    check = ink.ink_sim_check(plan, result)
    return {
        "source": "synthetic original ink scene (no book/media "
                  "material): one pushed drop plus one brush stroke "
                  "on a 64x64 paper patch, 20 steps",
        "capability": "visual.ink_sim",
        "plan": plan,
        "result": result,
        "check": check,
    }


DEMO_PATH = os.path.join(os.path.dirname(__file__), "..", "examples",
                         "ink_sim_demo.json")


# ------------------------------------------------------------------ الخطة

class PlanTests(unittest.TestCase):
    def test_defaults(self):
        plan = ink.ink_sim_plan()
        self.assertTrue(plan["ok"])
        self.assertEqual(plan["size"], 64)
        self.assertEqual(plan["steps"], 20)
        self.assertIn("fingerprint", plan)

    def test_bad_size_rejected(self):
        plan = ink.ink_sim_plan(size=4)
        self.assertFalse(plan["ok"])
        plan = ink.ink_sim_plan(size=256)
        self.assertFalse(plan["ok"])

    def test_negative_dt_rejected(self):
        plan = ink.ink_sim_plan(dt=-0.5)
        self.assertFalse(plan["ok"])

    def test_bad_drop_rejected(self):
        plan = ink.ink_sim_plan(
            drops=[{"x": 10, "y": 10, "radius": -2}])
        self.assertFalse(plan["ok"])

    def test_bad_stroke_rejected(self):
        plan = ink.ink_sim_plan(
            strokes=[{"points": [[1, 1]], "radius": 2}])
        self.assertFalse(plan["ok"])

    def test_too_many_steps_rejected(self):
        plan = ink.ink_sim_plan(steps=500)
        self.assertFalse(plan["ok"])


# ------------------------------------------------------------------ الحلّ

class SolveTests(unittest.TestCase):
    def test_mass_conserved(self):
        plan = demo_plan()
        result = ink.ink_sim_solve(plan)
        self.assertAlmostEqual(result["mass"], result["mass_initial"],
                               places=4)

    def test_non_negative_and_bounded(self):
        plan = demo_plan()
        result = ink.ink_sim_solve(plan)
        self.assertGreaterEqual(result["peak"], 0.0)
        # الذروة محدودة بالأولى حتى تسامح إعادة التطبيع (2٪).
        self.assertLessEqual(result["peak"],
                             result["peak_initial"] * 1.02)
        for row in result["grid"]:
            for val in row:
                self.assertGreaterEqual(val, 0.0)
                self.assertTrue(math.isfinite(val))

    def test_diffusion_spreads_and_lowers_peak(self):
        # انتشار قوي حتى يظهر الأثر في 20 خطوة.
        base = dict(
            size=64,
            drops=[{"x": 32, "y": 32, "radius": 5, "amount": 1.0}],
            steps=0, dt=0.5, diffusion=0.5)
        r0 = ink.ink_sim_solve(ink.ink_sim_plan(**base))
        r1 = ink.ink_sim_solve(
            ink.ink_sim_plan(**{**base, "steps": 20}))
        # الانتشار يوسّع الحبر ويخفض ذروته.
        self.assertLess(r1["peak"], r0["peak"])
        self.assertGreater(r1["bbox"][2] - r1["bbox"][0],
                           r0["bbox"][2] - r0["bbox"][0])

    def test_drop_adds_mass(self):
        plan = ink.ink_sim_plan(
            size=32, drops=[{"x": 16, "y": 16, "radius": 3,
                             "amount": 2.0}], steps=0)
        result = ink.ink_sim_solve(plan)
        self.assertGreater(result["mass"], 0.0)
        empty = ink.ink_sim_solve(ink.ink_sim_plan(size=32, steps=0))
        self.assertEqual(empty["mass"], 0.0)
        self.assertEqual(empty["centroid"], None)

    def test_push_moves_centroid(self):
        plan = ink.ink_sim_plan(
            size=48, drops=[{"x": 24, "y": 24, "radius": 4,
                             "amount": 1.0, "push_x": 6.0,
                             "push_y": 0.0}], steps=10)
        result = ink.ink_sim_solve(plan)
        self.assertGreater(result["centroid"][0], 24.0)

    def test_stroke_deposits_along_path(self):
        plan = ink.ink_sim_plan(
            size=48,
            strokes=[{"points": [[8, 40], [40, 40]], "radius": 3,
                      "amount": 1.0}], steps=0)
        result = ink.ink_sim_solve(plan)
        self.assertIsNotNone(result["bbox"])
        self.assertLessEqual(result["bbox"][0], 12)
        self.assertGreaterEqual(result["bbox"][2], 36)
        self.assertAlmostEqual(result["centroid"][1], 40.0, delta=2.0)

    def test_huge_dt_stays_finite(self):
        plan = ink.ink_sim_plan(
            size=32, drops=[{"x": 16, "y": 16, "radius": 3,
                             "amount": 1.0, "push_x": 50.0,
                             "push_y": -30.0}],
            steps=5, dt=25.0)
        result = ink.ink_sim_solve(plan)
        self.assertTrue(all(math.isfinite(v) for row in result["grid"]
                            for v in row))
        self.assertLessEqual(result["peak"],
                             result["peak_initial"] * 1.02)

    def test_deterministic(self):
        plan = demo_plan()
        a = ink.ink_sim_solve(plan)
        b = ink.ink_sim_solve(plan)
        self.assertEqual(a["grid_sha256"], b["grid_sha256"])

    def test_fingerprint_mismatch_raises(self):
        plan = demo_plan()
        plan["steps"] = 99
        with self.assertRaises(ValueError):
            ink.ink_sim_solve(plan)

    def test_edge_darkening_raises_local_max(self):
        tank = ink.InkTank(32)
        tank.drop(16, 16, 4, 1.0)
        tank.step(0.5)
        plain = max(max(row) for row in tank.ink)
        edged = tank.edge_darkening(0.6)
        self.assertGreater(max(max(row) for row in edged), plain)

    def test_render_png(self):
        tank = ink.InkTank(32)
        tank.drop(16, 16, 4, 1.0)
        tank.step(0.5)
        img = tank.render_image()
        self.assertEqual(img.size, (32, 32))
        self.assertEqual(img.mode, "RGB")
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        self.assertEqual(Image.open(io.BytesIO(buf.getvalue())).size,
                         (32, 32))


# ------------------------------------------------------------------ الفحص

class CheckTests(unittest.TestCase):
    def test_demo_scene_passes(self):
        plan = demo_plan()
        report = ink.ink_sim_report(plan)
        self.assertTrue(report["ok"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["capability"], "visual.ink_sim")
        self.assertIn("حبر", report["text"])

    def test_handler_and_info(self):
        report = ink.HANDLERS["visual.ink_sim"](
            {"size": 32,
             "drops": [{"x": 16, "y": 16, "radius": 3}],
             "steps": 5})
        self.assertTrue(report["ok"])
        self.assertIn("visual.ink_sim", ink.INFO)
        with self.assertRaises(ValueError):
            ink.HANDLERS["visual.ink_sim"]({"size": 4})

    def test_demo_file_hash_is_stable(self):
        with open(DEMO_PATH, "rb") as fh:
            raw = fh.read()
        demo = json.loads(raw)
        plan = ink.ink_sim_plan(**{
            k: demo["plan"][k]
            for k in ("size", "drops", "strokes", "steps", "dt",
                      "viscosity", "diffusion", "edge_strength")})
        result = ink.ink_sim_solve(plan)
        self.assertEqual(result["grid_sha256"],
                         demo["result"]["grid_sha256"])
        self.assertTrue(demo["check"]["ok"])
        self.assertEqual(result["size"], 64)


if __name__ == "__main__":
    unittest.main()
