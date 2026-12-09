"""اختبارات التصادم ثنائي الأبعاد (white_rose.collision)."""
import hashlib
import json
import math
import os
import unittest

from white_rose import collision as col


def demo_bodies():
    return [
        {"name": "red", "shape": "circle", "r": 0.35,
         "x": 0.0, "y": 5.0, "restitution": 0.55, "friction": 0.4},
        {"name": "gold", "shape": "circle", "r": 0.30,
         "x": 0.9, "y": 6.0, "restitution": 0.70, "friction": 0.3},
        {"name": "blue", "shape": "circle", "r": 0.28,
         "x": -0.9, "y": 5.5, "restitution": 0.45, "friction": 0.5},
        {"name": "crate", "shape": "box", "hx": 0.35, "hy": 0.35,
         "x": -1.6, "y": 4.0, "restitution": 0.3, "friction": 0.6},
    ]


def demo_plan():
    plan = col.collision_plan(demo_bodies(), duration_s=3.0)
    assert plan["ok"], plan["errors"]
    return plan


def build_demo():
    plan = demo_plan()
    trajectory = col.collision_solve(plan)
    check = col.collision_check(plan, trajectory)
    return {
        "source": "synthetic original drop scene (no book/media "
                  "material): three balls and one crate fall onto "
                  "the floor, bounce, slide and settle",
        "capability": "physics.collision",
        "plan": plan,
        "trajectory": trajectory,
        "trajectory_sha256": col.trajectory_sha256(trajectory),
        "check": check,
    }


DEMO_PATH = os.path.join(os.path.dirname(__file__), "..", "examples",
                         "collision_demo.json")


# ------------------------------------------------------------------ الخطة

class PlanTests(unittest.TestCase):
    def test_defaults_derive_steps(self):
        plan = demo_plan()
        self.assertEqual(plan["steps"], 180)
        self.assertEqual(plan["samples"], 91)
        self.assertIn("fingerprint", plan)

    def test_empty_bodies_rejected(self):
        plan = col.collision_plan([])
        self.assertFalse(plan["ok"])
        self.assertTrue(any("bodies" in e for e in plan["errors"]))

    def test_bad_shape_rejected(self):
        plan = col.collision_plan(
            [{"name": "x", "shape": "triangle", "r": 1.0}])
        self.assertFalse(plan["ok"])

    def test_negative_radius_rejected(self):
        plan = col.collision_plan(
            [{"name": "x", "shape": "circle", "r": -1.0}])
        self.assertFalse(plan["ok"])

    def test_negative_box_extent_rejected(self):
        plan = col.collision_plan(
            [{"name": "x", "shape": "box", "hx": 0.5, "hy": -0.5}])
        self.assertFalse(plan["ok"])

    def test_bad_type_rejected(self):
        plan = col.collision_plan(
            [{"name": "x", "shape": "circle", "r": 1.0,
              "type": "ghost"}])
        self.assertFalse(plan["ok"])

    def test_duplicate_names_rejected(self):
        plan = col.collision_plan([
            {"name": "a", "shape": "circle", "r": 1.0},
            {"name": "a", "shape": "circle", "r": 1.0}])
        self.assertFalse(plan["ok"])

    def test_restitution_range(self):
        plan = col.collision_plan(
            [{"name": "x", "shape": "circle", "r": 1.0,
              "restitution": 1.5}])
        self.assertFalse(plan["ok"])

    def test_duration_limit(self):
        plan = col.collision_plan(
            [{"name": "x", "shape": "circle", "r": 1.0}],
            duration_s=60.0)
        self.assertFalse(plan["ok"])


# ------------------------------------------------------------------ الحلّ

class SolveTests(unittest.TestCase):
    def test_elastic_head_on_swaps_velocities(self):
        plan = col.collision_plan([
            {"name": "a", "shape": "circle", "r": 0.5,
             "x": -2.0, "y": 5.0, "vx": 2.0,
             "restitution": 1.0, "friction": 0.0},
            {"name": "b", "shape": "circle", "r": 0.5,
             "x": 2.0, "y": 5.0, "vx": -2.0,
             "restitution": 1.0, "friction": 0.0},
        ], gravity=(0, 0), duration_s=2.0)
        self.assertTrue(plan["ok"])
        tr = col.collision_solve(plan)
        a, b = tr["final"]
        self.assertAlmostEqual(a["vx"], -2.0, places=4)
        self.assertAlmostEqual(b["vx"], 2.0, places=4)
        self.assertEqual(tr["collisions"], 1)
        self.assertAlmostEqual(tr["energy_final"],
                               tr["energy_initial"], places=6)

    def test_momentum_conserved_in_pair_collision(self):
        plan = col.collision_plan([
            {"name": "a", "shape": "circle", "r": 0.5,
             "x": -2.0, "y": 5.0, "vx": 3.0, "mass": 2.0,
             "restitution": 1.0, "friction": 0.0},
            {"name": "b", "shape": "circle", "r": 0.5,
             "x": 2.0, "y": 5.0, "vx": 0.0, "mass": 1.0,
             "restitution": 1.0, "friction": 0.0},
        ], gravity=(0, 0), duration_s=2.0)
        tr = col.collision_solve(plan)
        p0 = 2.0 * 3.0 + 1.0 * 0.0
        p1 = sum(b["vx"] * m for b, m in
                 zip(tr["final"], (2.0, 1.0)))
        self.assertAlmostEqual(p1, p0, places=4)

    def test_ball_falls_and_rests_on_floor(self):
        plan = col.collision_plan(
            [{"name": "ball", "shape": "circle", "r": 0.5,
              "x": 0.0, "y": 3.0, "restitution": 0.0,
              "friction": 0.5}], duration_s=3.0)
        tr = col.collision_solve(plan)
        final = tr["final"][0]
        self.assertAlmostEqual(final["y"], 0.5, places=3)
        self.assertAlmostEqual(final["vy"], 0.0, places=3)
        self.assertTrue(final["sleeping"])
        self.assertGreaterEqual(tr["collisions"], 1)

    def test_box_rests_on_floor(self):
        plan = col.collision_plan(
            [{"name": "crate", "shape": "box", "hx": 0.5, "hy": 0.4,
              "x": 0.0, "y": 3.0, "restitution": 0.0,
              "friction": 0.5}], duration_s=3.0)
        tr = col.collision_solve(plan)
        self.assertAlmostEqual(tr["final"][0]["y"], 0.4, places=3)
        self.assertEqual(tr["max_ground_penetration"], 0.0)

    def test_restitution_bounce_loses_height(self):
        plan = col.collision_plan(
            [{"name": "ball", "shape": "circle", "r": 0.5,
              "x": 0.0, "y": 4.0, "restitution": 0.5,
              "friction": 0.0}], duration_s=2.0)
        tr = col.collision_solve(plan)
        self.assertGreater(tr["collisions"], 0)
        first_floor = next(e["step"] for e in tr["events"]
                           if e["pair"][1] == "floor")
        ys = [s["bodies"][0]["y"] for s in tr["samples"]
              if s["step"] >= first_floor]
        # بعد أول لمس للأرض ترتد لكن لا تعود لارتفاع البداية.
        apex = max(ys)
        self.assertLess(apex, 4.0)
        self.assertGreater(apex, 0.6)

    def test_fixed_body_never_moves(self):
        plan = col.collision_plan([
            {"name": "wall", "shape": "box", "hx": 0.5, "hy": 2.0,
             "x": 2.0, "y": 2.0, "type": "fixed"},
            {"name": "ball", "shape": "circle", "r": 0.5,
             "x": -2.0, "y": 2.0, "vx": 4.0,
             "restitution": 0.5, "friction": 0.0},
        ], gravity=(0, 0), duration_s=2.0)
        tr = col.collision_solve(plan)
        wall = tr["final"][0]
        self.assertEqual((wall["x"], wall["y"]), (2.0, 2.0))
        self.assertLess(tr["final"][1]["vx"], 0.0)
        self.assertGreaterEqual(tr["collisions"], 1)

    def test_kinematic_body_pushes_dynamic(self):
        plan = col.collision_plan([
            {"name": "pusher", "shape": "box", "hx": 0.5, "hy": 0.5,
             "x": -2.0, "y": 1.0, "type": "kinematic", "vx": 2.0},
            {"name": "ball", "shape": "circle", "r": 0.5,
             "x": 0.0, "y": 1.0, "restitution": 0.0,
             "friction": 0.0},
        ], gravity=(0, 0), duration_s=1.5)
        tr = col.collision_solve(plan)
        self.assertGreater(tr["final"][1]["x"], 0.0)
        self.assertGreater(tr["final"][1]["vx"], 0.0)

    def test_friction_slows_sliding_box(self):
        plan = col.collision_plan(
            [{"name": "crate", "shape": "box", "hx": 0.5, "hy": 0.5,
              "x": 0.0, "y": 0.5, "vx": 3.0, "restitution": 0.0,
              "friction": 0.8}], duration_s=3.0)
        tr = col.collision_solve(plan)
        self.assertLess(abs(tr["final"][0]["vx"]), 0.05)

    def test_circle_box_collision_resolves(self):
        plan = col.collision_plan([
            {"name": "ball", "shape": "circle", "r": 0.5,
             "x": -2.0, "y": 1.0, "vx": 3.0,
             "restitution": 0.5, "friction": 0.0},
            {"name": "block", "shape": "box", "hx": 0.5, "hy": 0.5,
             "x": 0.0, "y": 1.0, "restitution": 0.5,
             "friction": 0.0},
        ], gravity=(0, 0), duration_s=2.0)
        tr = col.collision_solve(plan)
        self.assertGreaterEqual(tr["collisions"], 1)
        self.assertEqual(tr["max_overlap"], 0.0)

    def test_deterministic(self):
        plan = demo_plan()
        a = col.collision_solve(plan)
        b = col.collision_solve(plan)
        self.assertEqual(col.trajectory_sha256(a),
                         col.trajectory_sha256(b))

    def test_snapshot_restore_reproduces(self):
        plan = demo_plan()
        world = col._World(plan)
        for _ in range(30):
            world.step()
        snap = world.snapshot()
        for _ in range(30):
            world.step()
        first_run = [(b.x, b.y, b.vx, b.vy) for b in world.bodies]
        world.restore(snap)
        for _ in range(30):
            world.step()
        second_run = [(b.x, b.y, b.vx, b.vy) for b in world.bodies]
        for f, s in zip(first_run, second_run):
            for a, b in zip(f, s):
                self.assertAlmostEqual(a, b, places=9)

    def test_fingerprint_mismatch_raises(self):
        plan = demo_plan()
        plan["duration_s"] = 9.0
        with self.assertRaises(ValueError):
            col.collision_solve(plan)


# ------------------------------------------------------------------ الفحص

class CheckTests(unittest.TestCase):
    def test_drop_scene_passes(self):
        plan = demo_plan()
        report = col.collision_report(plan)
        self.assertTrue(report["ok"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["capability"], "physics.collision")
        self.assertGreater(report["collisions"], 0)
        self.assertIn("تصادم", report["text"])

    def test_energy_growth_is_caught(self):
        plan = demo_plan()
        tr = col.collision_solve(plan)
        tr["energy_final"] = tr["energy_initial"] + 100.0
        check = col.collision_check(plan, tr)
        self.assertFalse(check["ok"])
        self.assertTrue(any(f["code"] == "collision-energy-grew"
                            for f in check["findings"]))

    def test_handler_and_info(self):
        report = col.HANDLERS["physics.collision"](
            {"bodies": demo_bodies(), "duration_s": 1.0})
        self.assertTrue(report["ok"])
        self.assertIn("physics.collision", col.INFO)
        with self.assertRaises(ValueError):
            col.HANDLERS["physics.collision"](
                {"bodies": [{"name": "x", "shape": "circle",
                             "r": -1.0}]})

    def test_demo_file_hash_is_stable(self):
        with open(DEMO_PATH, "rb") as fh:
            raw = fh.read()
        demo = json.loads(raw)
        plan = col.collision_plan(**{
            k: demo["plan"][k]
            for k in ("bodies", "gravity", "time_step", "ground_y",
                      "duration_s", "sample_every", "sleep_speed",
                      "sleep_time")})
        trajectory = col.collision_solve(plan)
        self.assertEqual(col.trajectory_sha256(trajectory),
                         demo["trajectory_sha256"])
        self.assertTrue(demo["check"]["ok"])
        self.assertEqual(len(trajectory["samples"]), 91)


if __name__ == "__main__":
    unittest.main()
