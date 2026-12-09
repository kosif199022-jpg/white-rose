"""اختبارات المخرج (white_rose.director)."""
import unittest

from white_rose import director as d


BRIEF = ("dua reel at dusk: the two characters listen to a recitation "
         "in a quiet courtyard")


def clean_observations():
    return {
        "characters": "only the two characters: the girl with her braid "
                      "and the boy with his glasses",
        "likeness": "likeness is clear and recognisable",
        "usual_appearance": "both in everyday dress as usual",
        "caricature": "natural proportions, no exaggeration",
        "dignity": "calm and dignified expressions",
        "framing": "full figure, well framed",
        "view": "three-quarter view",
        "background": "plain unobtrusive background",
        "light": "single soft diffused light",
        "value_separation": "clear separation of light and shadow",
        "shadow": "shadow with detail and reflected light",
        "gamut": "limited harmonious palette",
        "text_in_image": "clean image, no text",
    }


class RulesCatalogTests(unittest.TestCase):
    def test_rules_count_102(self):
        self.assertEqual(len(d.RULES), 102)

    def test_rules_have_title_group_kinds_note(self):
        for rid, rule in d.RULES.items():
            self.assertTrue(rule["title"], rid)
            self.assertTrue(rule["group"], rid)
            self.assertTrue(rule["kinds"], rid)
            self.assertTrue(rule["note"], rid)
            for kind in rule["kinds"]:
                self.assertIn(kind, d.KINDS)

    def test_kind_rules_subset(self):
        figure = d.director_rules("figure")
        self.assertTrue(all("figure" in r["kinds"] for r in figure))
        self.assertLess(len(figure), 102)
        self.assertGreater(len(figure), 50)

    def test_bad_kind_rejected(self):
        with self.assertRaises(ValueError):
            d.director_rules("video")


class DirectTests(unittest.TestCase):
    def test_prompt_from_brief(self):
        direction = d.direct(BRIEF)
        prompt = direction["image_prompt"]
        self.assertIn(BRIEF, prompt)
        self.assertIn(d.GIRL, prompt)
        self.assertIn(d.BOY, prompt)
        self.assertIn("Only these two characters", prompt)
        self.assertIn("no on-screen text", prompt)
        self.assertIn("9:16", prompt)
        self.assertEqual(direction["kind"], "figure")
        self.assertEqual(direction["rules_total"], 102)
        self.assertTrue(direction["rules_applied"])

    def test_prompt_has_anatomy_slots(self):
        direction = d.direct(BRIEF, kind="portrait")
        prompt = direction["image_prompt"]
        for label in ("Role:", "Subject:", "Characters:", "Action:",
                      "Camera:", "Format:"):
            self.assertIn(label, prompt)

    def test_override_recorded_with_rules(self):
        direction = d.direct(BRIEF, light="warm lantern light from above")
        self.assertEqual(len(direction["overrides"]), 1)
        self.assertEqual(direction["overrides"][0]["option"], "light")
        self.assertIn("CIVARDI-12",
                      direction["overrides"][0]["rules_touched"])
        self.assertIn("warm lantern light",
                      direction["image_prompt"])

    def test_characters_cannot_be_overridden(self):
        with self.assertRaises(ValueError):
            d.direct(BRIEF, characters="someone else")

    def test_empty_brief_rejected(self):
        with self.assertRaises(ValueError):
            d.direct("   ")

    def test_unknown_option_rejected(self):
        with self.assertRaises(ValueError):
            d.direct(BRIEF, camera_angle="low")


class CritiqueTests(unittest.TestCase):
    def test_critique_catches_third_character(self):
        direction = d.direct(BRIEF)
        obs = clean_observations()
        obs["characters"] = ("a third character joins them, another man "
                             "standing behind")
        review = d.critique(obs, direction)
        self.assertEqual(review["verdict"], "revise")
        self.assertIn("characters", review["failed"])
        failed = [c for c in review["checks"]
                  if c["aspect"] == "characters"][0]
        self.assertEqual(failed["rule"], "ROSE-CHARACTER-LOCK")
        self.assertEqual(failed["status"], "fail")
        self.assertIsNotNone(review["revised_prompt"])
        self.assertIn("third", review["revised_prompt"].casefold())

    def test_critique_catches_text_in_image(self):
        direction = d.direct(BRIEF)
        obs = clean_observations()
        obs["text_in_image"] = ("Arabic title text written inside the image")
        review = d.critique(obs, direction)
        self.assertEqual(review["verdict"], "revise")
        self.assertIn("text_in_image", review["failed"])
        self.assertIsNotNone(review["revised_prompt"])

    def test_critique_passes_clean_scene(self):
        direction = d.direct(BRIEF)
        review = d.critique(clean_observations(), direction)
        self.assertEqual(review["verdict"], "pass")
        self.assertEqual(review["failures"], 0)
        self.assertIsNone(review["revised_prompt"])

    def test_revision_keeps_passing_parts(self):
        direction = d.direct(BRIEF)
        obs = clean_observations()
        obs["light"] = "multiple lights, harsh and conflicting"
        review = d.critique(obs, direction)
        self.assertEqual(review["verdict"], "revise")
        self.assertTrue(review["revised_prompt"].startswith(
            direction["image_prompt"]))
        self.assertIn("Corrections", review["revised_prompt"])
        self.assertIn("light", review["revised_prompt"])

    def test_unobserved_aspect_is_unknown_not_fail(self):
        direction = d.direct(BRIEF)
        review = d.critique({}, direction)
        self.assertEqual(review["verdict"], "pass")
        self.assertTrue(all(c["status"] in ("unknown", "pass")
                            for c in review["checks"]))

    def test_negated_contradiction_does_not_fail(self):
        direction = d.direct(BRIEF)
        obs = clean_observations()
        obs["characters"] = "no third character, only the two characters"
        review = d.critique(obs, direction)
        failed = [c for c in review["checks"]
                  if c["aspect"] == "characters"][0]
        self.assertEqual(failed["status"], "pass")

    def test_bad_direction_rejected(self):
        with self.assertRaises(ValueError):
            d.critique({}, {"kind": "video"})
        with self.assertRaises(ValueError):
            d.critique("not a dict", d.direct(BRIEF))


class ReportHandlerTests(unittest.TestCase):
    def test_report_without_observations(self):
        report = d.director_report(d.direct(BRIEF))
        self.assertEqual(report["capability"], "direct.director_rules")
        self.assertEqual(report["verdict"], "not_checked")
        self.assertTrue(report["ok"])
        self.assertIn("المخرج", report["text"])

    def test_report_with_observations(self):
        report = d.director_report(d.direct(BRIEF), clean_observations())
        self.assertEqual(report["verdict"], "pass")
        self.assertTrue(report["ok"])
        self.assertIn("يمر", report["text"])

    def test_handler_roundtrip(self):
        result = d.HANDLERS["direct.director_rules"]({
            "brief": BRIEF, "kind": "figure",
            "observations": clean_observations()})
        self.assertEqual(result["capability"], "direct.director_rules")
        self.assertEqual(result["verdict"], "pass")
        self.assertEqual(result["rules_total"], 102)

    def test_handler_needs_brief(self):
        with self.assertRaises(ValueError):
            d.HANDLERS["direct.director_rules"]({"kind": "figure"})

    def test_info_contract(self):
        self.assertIn("direct.director_rules", d.INFO)
        purpose, inputs = d.INFO["direct.director_rules"]
        self.assertIn("brief", inputs)
        self.assertTrue(purpose)


if __name__ == "__main__":
    unittest.main()
