import unittest
from white_rose import rapier

SPEC = {"steps": 360,
        "bodies": [{"name": "a", "shape": "ball", "x": 0.0, "y": 2.0,
                    "radius": 0.25},
                   {"name": "b", "shape": "ball", "x": 0.1, "y": 3.0,
                    "radius": 0.25},
                   {"name": "shelf", "shape": "box", "x": 2.0, "y": 0.5,
                    "radius": 0.5, "fixed": True}]}

def bundle(**over):
    data = {"film": {"name": "domino"}, "licence": "MIT / Apache-2.0",
            "source": {"link_mode": "optional-external"},
            "spec": SPEC, "status": "completed", "accepted": []}
    data.update(over)
    return data

class RapierTests(unittest.TestCase):
    def test_balls_fall_and_collide(self):
        out = rapier.rapier_compile(SPEC)
        self.assertGreater(out["collisions"], 0)
        self.assertGreater(out["floor_hits"], 0)
        for body in out["final"]:
            if not body["fixed"]:
                self.assertGreaterEqual(body["y"], 0.24)
    def test_deterministic(self):
        self.assertEqual(rapier.rapier_compile(SPEC)["sha256"],
                         rapier.rapier_compile(SPEC)["sha256"])
    def test_energy_bounded(self):
        out = rapier.rapier_compile(SPEC)
        self.assertLessEqual(out["energy_gain_ratio"], 1.05)
    def test_jsx_generated(self):
        out = rapier.rapier_compile(SPEC)
        self.assertIn("@react-three/rapier", out["jsx"])
        self.assertIn("RigidBody", out["jsx"])
        self.assertTrue(out["jsx_sha256"])
    def test_joint_spring(self):
        spec = {"steps": 240,
                "bodies": [{"name": "anchor", "x": 0, "y": 3,
                            "radius": 0.1, "fixed": True},
                           {"name": "weight", "x": 0, "y": 1.5,
                            "radius": 0.2}],
                "joints": [{"kind": "spring", "a": "anchor",
                            "b": "weight", "length": 1.0,
                            "stiffness": 80}]}
        out = rapier.rapier_compile(spec)
        self.assertEqual(len(out["joints"]), 1)
        self.assertLessEqual(out["energy_gain_ratio"], 1.05)
    def test_bad_body_refused(self):
        with self.assertRaises(ValueError):
            rapier.rapier_compile({"bodies": [{"name": "x",
                                               "restitution": 2}]})
    def test_handler_ships(self):
        report = rapier.HANDLERS["film.rapier"](bundle())
        self.assertTrue(report["ok"], report["text"])
    def test_coverage_six(self):
        self.assertEqual(rapier.rapier_coverage()["enforced"], 6)

if __name__ == "__main__":
    unittest.main()
