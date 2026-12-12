"""اختبارات العدّة الإجرائية (white_rose.procedural / motion.procedural)."""
import json
import math
import unittest

from white_rose import core  # noqa: F401  (package loads)
from white_rose import procedural as pr


class EasingTests(unittest.TestCase):
    def test_penner_set_complete_31(self):
        # linear + 10 عائلات × in/out/in_out
        self.assertEqual(len(pr.EASINGS), 31)
        for fam in ("quad", "cubic", "quart", "quint", "sine", "expo",
                    "circ", "back", "elastic", "bounce"):
            for suffix in ("_in", "_out", "_in_out"):
                self.assertIn(fam + suffix, pr.EASINGS)

    def test_endpoints_exact_and_clamped(self):
        for name in pr.EASING_NAMES:
            self.assertEqual(pr.ease(name, 0.0), 0.0, name)
            self.assertEqual(pr.ease(name, 1.0), 1.0, name)
            self.assertEqual(pr.ease(name, -5.0), 0.0, name)
            self.assertEqual(pr.ease(name, 5.0), 1.0, name)

    def test_known_values(self):
        self.assertAlmostEqual(pr.ease("quad_in", 0.5), 0.25)
        self.assertAlmostEqual(pr.ease("quad_out", 0.5), 0.75)
        self.assertAlmostEqual(pr.ease("cubic_in_out", 0.5), 0.5)
        self.assertAlmostEqual(pr.ease("sine_out", 1.0), 1.0)
        # back_out يتجاوز 1 قبل النهاية (ترقّب/تجاوز مقصود)
        self.assertGreater(pr.ease("back_out", 0.8), 1.0)
        # bounce_out يلامس 1 ثم يرتدّ تحتها
        self.assertAlmostEqual(pr.ease("bounce_out", 1 / 2.75), 1.0,
                               places=6)
        self.assertLess(pr.ease("bounce_out", 0.5), 1.0)

    def test_monotonic_families(self):
        for name in ("quad_in", "cubic_out", "sine_in_out", "expo_out",
                     "circ_in", "linear"):
            vals = [pr.ease(name, i / 50) for i in range(51)]
            self.assertEqual(vals, sorted(vals), name)

    def test_unknown_easing_rejected(self):
        with self.assertRaises(ValueError):
            pr.ease("wobble", 0.5)


class TimelineTests(unittest.TestCase):
    TRACKS = [{"name": "x", "keys": [[0, 0.0, "quad_in"], [1, 100.0],
                                     [2, 100.0]]},
              {"name": "o", "keys": [[0.5, 0.0], [1.5, 1.0]]}]

    def test_sample_eased_and_held(self):
        self.assertEqual(pr.timeline_sample(self.TRACKS, 0, 2)["x"], 0.0)
        self.assertAlmostEqual(
            pr.timeline_sample(self.TRACKS, 0.5, 2)["x"], 25.0)
        self.assertEqual(pr.timeline_sample(self.TRACKS, 2, 2)["x"], 100.0)
        # قبل أول مفتاح: تثبيت لا استقراء
        self.assertEqual(pr.timeline_sample(self.TRACKS, 0, 2)["o"], 0.0)

    def test_loop_modes(self):
        once = pr.timeline_sample(self.TRACKS, 99, 2, "once")["x"]
        loop = pr.timeline_sample(self.TRACKS, 2.5, 2, "loop")["x"]
        ping = pr.timeline_sample(self.TRACKS, 3.5, 2, "pingpong")["x"]
        self.assertEqual(once, 100.0)
        self.assertAlmostEqual(loop, pr.timeline_sample(
            self.TRACKS, 0.5, 2)["x"])
        self.assertAlmostEqual(ping, loop)
        with self.assertRaises(ValueError):
            pr.timeline_sample(self.TRACKS, 0, 2, "rewind")

    def test_frames_count_and_bad_keys(self):
        frames = pr.timeline_frames(self.TRACKS, 2, fps=10)
        self.assertEqual(len(frames), 21)
        with self.assertRaises(ValueError):
            pr.timeline_sample([{"name": "a", "keys": [[0, 0], [0, 1]]}],
                               0, 1)


class SpringTests(unittest.TestCase):
    def test_underdamped_overshoots_and_settles(self):
        sim = pr.spring_simulate(0.0, 1.0, stiffness=120, damping=6,
                                 fps=60, duration=3.0)
        self.assertLess(sim["damping_ratio"], 1.0)
        self.assertGreater(sim["overshoot_fraction"], 0.05)
        self.assertIsNotNone(sim["settle_t"])
        self.assertAlmostEqual(sim["final"], 1.0, places=3)

    def test_critically_damped_no_overshoot(self):
        k, m = 100.0, 1.0
        c = 2 * math.sqrt(k * m)
        sim = pr.spring_simulate(0.0, 1.0, stiffness=k, damping=c,
                                 fps=120, duration=2.0)
        self.assertAlmostEqual(sim["damping_ratio"], 1.0, places=6)
        self.assertEqual(sim["overshoot_fraction"], 0.0)
        self.assertAlmostEqual(sim["final"], 1.0, places=3)

    def test_invalid_params(self):
        with self.assertRaises(ValueError):
            pr.spring_step(0, 0, 1, stiffness=0, damping=1)


class SteeringTests(unittest.TestCase):
    def test_seek_points_at_target_and_is_clamped(self):
        s = pr.seek([0, 0], [0, 0], [100, 0], max_speed=4, max_force=0.5)
        self.assertAlmostEqual(math.hypot(*s), 0.5)
        self.assertGreater(s[0], 0)
        self.assertAlmostEqual(s[1], 0.0)

    def test_flee_opposite_and_panic_radius(self):
        s = pr.flee([0, 0], [0, 0], [10, 0], 4, 10)
        self.assertLess(s[0], 0)
        far = pr.flee([0, 0], [0, 0], [500, 0], 4, 10, panic_radius=50)
        self.assertEqual(far, (0.0, 0.0))

    def test_arrive_converges_without_orbiting(self):
        pos, vel = [0.0, 0.0], [0.0, 0.0]
        for _ in range(600):
            s = pr.arrive(pos, vel, [100, 50], 4.0, 0.5, slow_radius=60)
            pos, vel = pr.agent_step(pos, vel, s, 4.0)
            pos, vel = list(pos), list(vel)
        self.assertLess(math.hypot(pos[0] - 100, pos[1] - 50), 1.0)
        self.assertLess(math.hypot(*vel), 0.1)

    def test_wander_deterministic(self):
        a = pr.wander([0, 0], [1, 0], 0.7, 3, 0.5)
        b = pr.wander([0, 0], [1, 0], 0.7, 3, 0.5)
        self.assertEqual(a, b)


class FlockTests(unittest.TestCase):
    def test_seeded_deterministic_and_bounded(self):
        a = pr.flock_simulate(seed=7, count=16, steps=30)
        b = pr.flock_simulate(seed=7, count=16, steps=30)
        c = pr.flock_simulate(seed=8, count=16, steps=30)
        self.assertEqual(a, b)
        self.assertNotEqual(a["frames"][-1], c["frames"][-1])
        for frame in a["frames"]:
            for boid in frame["boids"]:
                self.assertTrue(0 <= boid["pos"][0] < 640)
                self.assertTrue(0 <= boid["pos"][1] < 360)
                self.assertLessEqual(math.hypot(*boid["vel"]), 3.2 + 1e-6)

    def test_separation_pushes_close_boids_apart(self):
        boids = [{"pos": [100, 100], "vel": [1, 0]},
                 {"pos": [105, 100], "vel": [1, 0]}]
        forces = pr.flock_forces(boids, weights=(1.0, 0.0, 0.0))
        self.assertLess(forces[0][0], 0)   # الأيسر يُدفع يسارًا
        self.assertGreater(forces[1][0], 0)

    def test_isolated_boid_no_force(self):
        forces = pr.flock_forces([{"pos": [0, 0], "vel": [1, 0]}])
        self.assertEqual(forces, [(0.0, 0.0)])


class LSystemTests(unittest.TestCase):
    def test_parallel_rewrite_algae(self):
        # مثال الطحالب الكلاسيكي: أطوال فيبوناتشي
        rules = {"A": "AB", "B": "A"}
        self.assertEqual(pr.lsystem_expand("A", rules, 0), "A")
        self.assertEqual(pr.lsystem_expand("A", rules, 3), "ABAAB")
        self.assertEqual(len(pr.lsystem_expand("A", rules, 6)), 21)

    def test_turtle_branching_segments(self):
        sentence = pr.lsystem_expand(
            "F", {"F": "FF+[+F-F-F]-[-F+F+F]"}, 2)
        segs = pr.lsystem_turtle(sentence, step=5, angle_deg=25,
                                 start=(0, 0), heading_deg=-90)
        self.assertEqual(segs[0][:2], [0.0, 0.0])
        self.assertGreater(len(segs), 20)
        for seg in segs:
            self.assertAlmostEqual(
                math.hypot(seg[2] - seg[0], seg[3] - seg[1]), 5.0, places=5)

    def test_guards(self):
        with self.assertRaises(ValueError):
            pr.lsystem_expand("F", {"F": "FFFFFFFFFF"}, 10)
        with self.assertRaises(ValueError):
            pr.lsystem_turtle("F]F")
        with self.assertRaises(ValueError):
            pr.lsystem_turtle("F[F")


class SimulateTests(unittest.TestCase):
    def test_plan_and_simulate_fingerprint(self):
        spec = {"seed": 3, "frames": 60, "boids": 12}
        plan = pr.procedural_plan(spec)
        self.assertTrue(plan["ok"], plan["errors"])
        a = pr.procedural_simulate(spec)
        b = pr.procedural_simulate(spec)
        self.assertEqual(a["fingerprint"], b["fingerprint"])
        self.assertEqual(len(a["frames"]), 61)
        self.assertEqual(len(a["frames"][0]["boids"]), 12)
        self.assertIn("reveal", a["frames"][0]["tracks"])
        self.assertGreater(len(a["lsystem"]["segments"]), 0)
        json.dumps(a)  # قابل لـJSON بالكامل

    def test_invalid_spec_rejected(self):
        self.assertFalse(pr.procedural_plan({"boids": 99999})["ok"])
        with self.assertRaises(ValueError):
            pr.procedural_simulate({"frames": 0})


if __name__ == "__main__":
    unittest.main()
