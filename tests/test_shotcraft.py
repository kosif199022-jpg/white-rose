import unittest
from white_rose import shotcraft

CARDS = [{"name": "open", "goal": "show product", "camera": "push-in",
          "duration": 2.1, "on_screen_text": "جديد"},
         {"name": "detail", "goal": "texture", "camera": "orbit",
          "duration": 1.9},
         {"name": "close", "goal": "logo", "duration": 1.0}]

def bundle(**over):
    data = {"film": {"name": "promo"}, "licence": "Apache-2.0; Remotion separate",
            "source": {"link_mode": "optional-external"},
            "cards": CARDS, "target_seconds": 5.0,
            "beat_times": [0, 1, 2, 3, 4, 5],
            "status": "completed", "accepted": []}
    data.update(over)
    return data

class ShotcraftTests(unittest.TestCase):
    def test_board_timed(self):
        out = shotcraft.shotcraft_compile(CARDS, target_seconds=5.0)
        self.assertEqual(out["total_seconds"], 5.0)
        self.assertEqual(out["target_delta"], 0.0)
    def test_cuts_snap_to_beats(self):
        out = shotcraft.shotcraft_compile(
            CARDS, beat_times=[0, 1, 2, 3, 4, 5])
        self.assertEqual(out["shots"][0]["end"], 2.0)
        self.assertEqual(out["shots"][1]["start"], 2.0)
        self.assertTrue(out["snapped_cuts"])
    def test_text_overload_warned(self):
        cards = [dict(CARDS[0], duration=0.5,
                      on_screen_text="كلام كثير جدا لا يقرأ في نصف ثانية ابدا")]
        report = shotcraft.HANDLERS["film.shotcraft"](
            bundle(cards=cards, beat_times=[]))
        self.assertGreater(report["warnings"], 0)
    def test_renderer_code_refused(self):
        with self.assertRaises(ValueError):
            shotcraft.shotcraft_compile([dict(CARDS[0], remotion="x")])
    def test_bad_camera_refused(self):
        with self.assertRaises(ValueError):
            shotcraft.shotcraft_compile([dict(CARDS[0], camera="drone")])
    def test_handler_ships(self):
        report = shotcraft.HANDLERS["film.shotcraft"](bundle())
        self.assertTrue(report["ok"], report["text"])
    def test_external_declared(self):
        out = shotcraft.shotcraft_compile(CARDS)
        self.assertFalse(out["external"]["available"])
        self.assertIn("company licence", out["external"]["licence"])
    def test_coverage_six(self):
        self.assertEqual(shotcraft.shotcraft_coverage()["enforced"], 6)

if __name__ == "__main__":
    unittest.main()
