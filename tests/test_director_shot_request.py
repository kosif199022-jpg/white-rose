"""Living Pen pilot shot metadata, without claiming a render."""
import unittest

from white_rose import director


class DirectorShotRequestTests(unittest.TestCase):
    def call(self, **options):
        return director.HANDLERS["direct.director_rules"](
            {"brief": "مشهد مطر هادي", "kind": "landscape", **options})

    def test_arabic_duration_and_two_styles(self):
        out = self.call(seconds=10, styles=["ألوان مائية", "حبر"])
        self.assertEqual(out["brief"], "مشهد مطر هادي")
        self.assertEqual(out["result_type"], "plan_only")
        self.assertEqual(out["requested_duration_seconds"], 10)
        self.assertEqual(out["requested_styles"], ["ألوان مائية", "حبر"])
        self.assertIn("ألوان مائية + حبر", out["prompt"])
        self.assertTrue(any(v["option"] == "style" for v in out["overrides"]))

    def test_unmodified_default_report(self):
        self.assertNotIn("result_type", self.call())
        self.assertIn("حبر", self.call(style="حبر")["prompt"])

    def test_reject_bad_durations_and_empty_or_conflicting_styles(self):
        for entry in ({"seconds":True}, {"seconds":float("nan")}, {"seconds":0},
                      {"seconds":601}, {"seconds":None}, {"styles":[" "]},
                      {"styles":["ink"], "style":"wash"}):
            with self.subTest(entry=entry), self.assertRaises(ValueError):
                self.call(**entry)
