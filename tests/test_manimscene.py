import unittest
from white_rose import manimscene

SPEC = {"class_name": "DawnScene",
        "objects": [{"name": "title", "kind": "text", "text": "النور"},
                    {"name": "eq", "kind": "math", "text": "x^2"}],
        "animations": [{"kind": "write", "target": "title", "duration": 1.5},
                       {"kind": "fade_in", "target": "eq", "duration": 1.0},
                       {"kind": "wait", "duration": 0.5}]}

def bundle(**over):
    data = {"film": {"name": "dawn"}, "licence": "MIT",
            "source": {"link_mode": "optional-external"},
            "spec": SPEC, "status": "completed", "accepted": []}
    data.update(over)
    return data

class ManimsceneTests(unittest.TestCase):
    def test_timeline_and_code(self):
        out = manimscene.manimscene_compile(SPEC)
        self.assertEqual(out["total_seconds"], 3.0)
        self.assertIn("class DawnScene(Scene):", out["code"])
        compile(out["code"], "<t>", "exec")
    def test_unknown_target_refused(self):
        bad = dict(SPEC, animations=[{"kind": "write", "target": "nope"}])
        with self.assertRaises(ValueError):
            manimscene.manimscene_compile(bad)
    def test_arbitrary_code_refused(self):
        with self.assertRaises(ValueError):
            manimscene.manimscene_compile(dict(SPEC, code="import os"))
    def test_duplicate_object_refused(self):
        bad = dict(SPEC, objects=SPEC["objects"] * 2)
        with self.assertRaises(ValueError):
            manimscene.manimscene_compile(bad)
    def test_handler_ships_with_absence_warning(self):
        report = manimscene.HANDLERS["film.manimscene"](bundle())
        self.assertTrue(report["ok"], report["text"])
    def test_claimed_render_absent_blocks(self):
        out = manimscene.manimscene_compile(SPEC)
        if out["external"]["available"]:
            self.skipTest("manim installed here")
        report = manimscene.HANDLERS["film.manimscene"](
            bundle(rendered=out, claimed_render=True))
        self.assertFalse(report["ok"])
    def test_external_status_honest(self):
        status = manimscene.manimscene_external_status()
        self.assertEqual(status["licence"], "MIT")
    def test_coverage_six(self):
        self.assertEqual(manimscene.manimscene_coverage()["enforced"], 6)

if __name__ == "__main__":
    unittest.main()
