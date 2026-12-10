"""اختبارات مبادئ الحركة الاثني عشر في المخرج (PRINCIPLE-01..12)."""
import unittest

from white_rose import director as d


BRIEF = "the two characters wave goodbye at dusk in a quiet courtyard"

PASS_NOTES = {
    "motion_squash": "squash and stretch, volume preserved",
    "motion_anticipation": "anticipation counter-move before the wave",
    "motion_staging": "one focus per beat",
    "motion_method": "pose-to-pose method declared",
    "motion_follow_through": "follow-through: the braid lags behind",
    "motion_easing": "slow in and slow out",
    "motion_arcs": "hands move on arcs",
    "motion_secondary": "secondary action supports the wave",
    "motion_timing": "timing fits, heavier is slower",
    "motion_exaggeration": "slightly exaggerated motion",
    "motion_solid": "solid drawing in every pose",
    "motion_appeal": "appeal note: the shot is lovable",
}

FAIL_NOTES = {
    "motion_squash": "volume changes on landing, a dead stop",
    "motion_anticipation": "no anticipation, she appears by teleport",
    "motion_staging": "two focuses, competing actions",
    "motion_method": "method undeclared",
    "motion_follow_through": "the scarf stops dead with the body",
    "motion_easing": "linear motion at constant speed",
    "motion_arcs": "hands travel a straight line path",
    "motion_secondary": "secondary action competes and steals the focus",
    "motion_timing": "too fast for its weight, timing wrong",
    "motion_exaggeration": "flat motion, motion understated",
    "motion_solid": "broken volume, negative scale",
    "motion_appeal": "no appeal, unappealing shot",
}


class DisneyCatalogTests(unittest.TestCase):
    def test_rules_total_114(self):
        self.assertEqual(len(d.RULES), 114)

    def test_twelve_principles_figure_only(self):
        ids = ["PRINCIPLE-%02d" % i for i in range(1, 13)]
        for rid in ids:
            self.assertIn(rid, d.RULES)
            self.assertEqual(d.RULES[rid]["kinds"], ("figure",), rid)
            self.assertEqual(d.RULES[rid]["group"], "مبادئ الحركة", rid)
            self.assertTrue(d.RULES[rid]["title"], rid)
            self.assertTrue(d.RULES[rid]["note"], rid)
        figure_ids = {r["id"] for r in d.director_rules("figure")}
        self.assertTrue(set(ids) <= figure_ids)
        for kind in ("portrait", "landscape", "still_life"):
            kind_ids = {r["id"] for r in d.director_rules(kind)}
            self.assertFalse(set(ids) & kind_ids, kind)

    def test_figure_direction_applies_principles(self):
        direction = d.direct(BRIEF)
        self.assertEqual(direction["rules_total"], 114)
        for i in range(1, 13):
            self.assertIn("PRINCIPLE-%02d" % i, direction["rules_applied"])
        self.assertIn("Motion:", direction["image_prompt"])
        self.assertIn("anticipation", direction["image_prompt"])
        self.assertIn("arcs", direction["image_prompt"])

    def test_portrait_prompt_has_no_motion_plan(self):
        direction = d.direct(BRIEF, kind="portrait")
        self.assertIn("still image, no movement",
                      direction["image_prompt"])
        self.assertNotIn("PRINCIPLE-01", direction["rules_applied"])


class DisneyCritiqueTests(unittest.TestCase):
    def test_clean_motion_passes_all_twelve(self):
        review = d.critique(dict(PASS_NOTES), d.direct(BRIEF))
        motion = [c for c in review["checks"]
                  if c["aspect"].startswith("motion_")]
        self.assertEqual(len(motion), 12)
        self.assertTrue(all(c["status"] == "pass" for c in motion),
                        motion)
        self.assertEqual(review["verdict"], "pass")

    def test_each_principle_violation_fails(self):
        for aspect, note in FAIL_NOTES.items():
            review = d.critique({aspect: note}, d.direct(BRIEF))
            self.assertEqual(review["verdict"], "revise", aspect)
            self.assertIn(aspect, review["failed"], aspect)
            check = [c for c in review["checks"]
                     if c["aspect"] == aspect][0]
            self.assertTrue(check["rule"].startswith("PRINCIPLE-"),
                            aspect)
            self.assertIn(check["rule"], review["revised_prompt"])

    def test_motion_not_checked_for_portrait(self):
        review = d.critique(dict(FAIL_NOTES),
                            d.direct(BRIEF, kind="portrait"))
        self.assertFalse([c for c in review["checks"]
                          if c["aspect"].startswith("motion_")])
        self.assertEqual(review["verdict"], "pass")

    def test_handler_reports_114(self):
        result = d.HANDLERS["direct.director_rules"]({
            "brief": BRIEF, "kind": "figure",
            "observations": dict(PASS_NOTES)})
        self.assertEqual(result["rules_total"], 114)
        self.assertEqual(result["verdict"], "pass")


if __name__ == "__main__":
    unittest.main()
