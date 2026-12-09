"""اختبارات كتالوج قوالب برومبت (white_rose.template_catalog)."""
import json
import unittest

from white_rose import template_catalog as tc


class CatalogDataTests(unittest.TestCase):
    def test_total_86_in_14_categories(self):
        self.assertEqual(len(tc.TEMPLATES), 86)
        cats = tc.template_catalog_categories()
        self.assertEqual(len(cats), 14)
        self.assertEqual(sum(cats.values()), 86)

    def test_category_counts(self):
        cats = tc.template_catalog_categories()
        self.assertEqual(cats["Popular Explainer Looks"], 7)
        self.assertEqual(cats["Painterly"], 6)
        self.assertEqual(cats["Paper & Craft"], 7)
        self.assertEqual(cats["Cosmic & Psychedelic"], 2)
        self.assertEqual(cats["Generative & Type"], 6)

    def test_numbers_unique_1_to_86(self):
        numbers = sorted(t["n"] for t in tc.TEMPLATES)
        self.assertEqual(numbers, list(range(1, 87)))

    def test_slugs_unique_and_names_present(self):
        slugs = [t["slug"] for t in tc.TEMPLATES]
        self.assertEqual(len(set(slugs)), 86)
        for t in tc.TEMPLATES:
            self.assertTrue(t["name"])
            self.assertTrue(t["slug"])
            self.assertIn(t["category"],
                          tc.template_catalog_categories())

    def test_single_slot_everywhere(self):
        self.assertEqual(tc.SLOTS, ("topic_or_script",))

    def test_every_category_has_synthetic_example(self):
        for cat in tc.template_catalog_categories():
            self.assertIn(cat, tc.CATEGORY_EXAMPLES)
            ex = tc.CATEGORY_EXAMPLES[cat]
            self.assertIn("{topic_or_script}", ex)
            self.assertTrue(len(ex) > 40)

    def test_source_facts(self):
        self.assertEqual(tc.SOURCE_REPO,
                         "kosif199022-jpg/ai-style-atlas-prompts")
        self.assertEqual(tc.SOURCE_SHA,
                         "e557c99378b731c0c13b6dc3e742897daa38b6c9")
        self.assertEqual(tc.SOURCE_LICENSE, "none-declared")
        self.assertEqual(tc.SOURCE_ZIP_SIZE, 2432496)
        self.assertEqual(tc.SOURCE_ZIP_ENTRIES, 1)


class SearchTests(unittest.TestCase):
    def test_no_filter_returns_all(self):
        self.assertEqual(len(tc.template_catalog_search()), 86)

    def test_search_by_category(self):
        found = tc.template_catalog_search(category="Painterly")
        self.assertEqual(len(found), 6)
        self.assertTrue(all(t["category"] == "Painterly"
                            for t in found))

    def test_search_by_keyword_name(self):
        found = tc.template_catalog_search(keyword="noir")
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]["slug"], "film-noir")

    def test_search_keyword_case_insensitive(self):
        found = tc.template_catalog_search(keyword="WATERCOLOR")
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]["slug"], "watercolor")

    def test_search_keyword_in_slug(self):
        found = tc.template_catalog_search(keyword="win95")
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]["name"], "Win95 Desktop")

    def test_search_category_and_keyword(self):
        found = tc.template_catalog_search(category="Print",
                                           keyword="pop")
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]["slug"], "halftone-pop")

    def test_search_no_match(self):
        self.assertEqual(tc.template_catalog_search(keyword="zzzz"), [])

    def test_search_bad_types_rejected(self):
        with self.assertRaises(ValueError):
            tc.template_catalog_search(category=7)
        with self.assertRaises(ValueError):
            tc.template_catalog_search(keyword=["x"])


class GetFillTests(unittest.TestCase):
    def test_get_by_slug(self):
        t = tc.template_catalog_get("whiteboard")
        self.assertEqual(t["name"], "Whiteboard Explainer")
        self.assertEqual(t["n"], 4)
        self.assertEqual(t["category"], "Hand-Drawn")

    def test_get_by_number(self):
        t = tc.template_catalog_get(86)
        self.assertEqual(t["slug"], "truchet")
        self.assertEqual(t["category"], "Generative & Type")

    def test_get_unknown_rejected(self):
        with self.assertRaises(ValueError):
            tc.template_catalog_get("no-such-slug")
        with self.assertRaises(ValueError):
            tc.template_catalog_get(0)
        with self.assertRaises(ValueError):
            tc.template_catalog_get(87)
        with self.assertRaises(ValueError):
            tc.template_catalog_get(True)

    def test_fill_substitutes_topic(self):
        filled = tc.template_catalog_fill("whiteboard",
                                          "كيف يعمل القلم الحي")
        self.assertEqual(filled["template"]["slug"], "whiteboard")
        self.assertEqual(filled["slots"], ["topic_or_script"])
        self.assertIn("كيف يعمل القلم الحي", filled["prompt"])
        self.assertNotIn("{topic_or_script}", filled["prompt"])
        self.assertTrue(filled["synthetic"])

    def test_fill_by_number(self):
        filled = tc.template_catalog_fill(2, "المطر على النافذة")
        self.assertEqual(filled["template"]["slug"], "watercolor")
        self.assertIn("المطر على النافذة", filled["prompt"])

    def test_fill_trims_topic(self):
        filled = tc.template_catalog_fill("kawaii", "  قطة  ")
        self.assertEqual(filled["topic_or_script"], "قطة")

    def test_fill_empty_topic_rejected(self):
        for bad in ("", "   ", None, 42):
            with self.assertRaises(ValueError):
                tc.template_catalog_fill("whiteboard", bad)

    def test_fill_unknown_template_rejected(self):
        with self.assertRaises(ValueError):
            tc.template_catalog_fill("nope", "موضوع")


class PlanCheckReportTests(unittest.TestCase):
    def test_plan_full_catalog(self):
        plan = tc.template_catalog_plan()
        self.assertEqual(plan["total"], 86)
        self.assertEqual(plan["match_count"], 86)
        self.assertEqual(len(plan["categories"]), 14)
        self.assertIsNone(plan["filled"])
        self.assertEqual(plan["source"]["license"], "none-declared")

    def test_plan_with_fill(self):
        plan = tc.template_catalog_plan(slug="manga-panel",
                                        topic_or_script="رحلة بحرية")
        self.assertIsNotNone(plan["filled"])
        self.assertIn("رحلة بحرية", plan["filled"]["prompt"])

    def test_plan_slug_without_topic(self):
        plan = tc.template_catalog_plan(slug="bauhaus")
        self.assertEqual(plan["template"]["slug"], "bauhaus")
        self.assertIsNone(plan["filled"])

    def test_plan_unknown_slug_rejected(self):
        with self.assertRaises(ValueError):
            tc.template_catalog_plan(slug="nope")

    def test_check_ok_for_plain_search(self):
        plan = tc.template_catalog_plan(category="Print")
        check = tc.template_catalog_check(plan)
        self.assertTrue(check["ok"])
        self.assertEqual(check["errors"], 0)
        self.assertTrue(any(f["code"] == "license-undeclared"
                            for f in check["findings"]))

    def test_check_unknown_category_error(self):
        plan = tc.template_catalog_plan(category="لا توجد")
        check = tc.template_catalog_check(plan)
        self.assertFalse(check["ok"])
        self.assertEqual(check["errors"], 1)
        self.assertTrue(any(f["code"] == "unknown-category"
                            for f in check["findings"]))

    def test_check_no_match_keyword_warning(self):
        plan = tc.template_catalog_plan(keyword="zzzz")
        check = tc.template_catalog_check(plan)
        self.assertTrue(check["ok"])
        self.assertTrue(any(f["code"] == "no-match"
                            for f in check["findings"]))

    def test_check_topic_without_template_warning(self):
        plan = tc.template_catalog_plan(topic_or_script="موضوع")
        check = tc.template_catalog_check(plan)
        self.assertTrue(check["ok"])
        self.assertTrue(any(f["code"] == "topic-without-template"
                            for f in check["findings"]))

    def test_report_json_serializable(self):
        plan = tc.template_catalog_plan(keyword="noir")
        report = tc.template_catalog_report(plan)
        self.assertEqual(report["capability"],
                         "prompt.template_catalog")
        self.assertEqual(report["match_count"], 1)
        json.dumps(report, ensure_ascii=False)
        self.assertIn("كتالوج قوالب", report["text"])

    def test_text_shows_filled(self):
        plan = tc.template_catalog_plan(slug="whiteboard",
                                        topic_or_script="المطر")
        self.assertIn("whiteboard", tc.template_catalog_text(plan))

    def test_bad_plan_rejected(self):
        with self.assertRaises(ValueError):
            tc.template_catalog_check({"kind": "nope"})
        with self.assertRaises(ValueError):
            tc.template_catalog_report({})


class HandlerTests(unittest.TestCase):
    def test_handler_empty_payload(self):
        report = tc.HANDLERS["prompt.template_catalog"]({})
        self.assertEqual(report["total"], 86)
        self.assertTrue(report["ok"])

    def test_handler_search_and_fill(self):
        report = tc.HANDLERS["prompt.template_catalog"](
            {"category": "Hand-Drawn", "slug": "chalkboard",
             "topic_or_script": "جدول الضرب"})
        self.assertEqual(report["match_count"], 7)
        self.assertIn("جدول الضرب", report["filled"]["prompt"])

    def test_handler_bad_payload(self):
        with self.assertRaises(ValueError):
            tc.HANDLERS["prompt.template_catalog"]("not a dict")
        with self.assertRaises(ValueError):
            tc.HANDLERS["prompt.template_catalog"](
                {"category": "لا توجد", "slug": "nope"})

    def test_info_registered(self):
        self.assertIn("prompt.template_catalog", tc.HANDLERS)
        self.assertIn("prompt.template_catalog", tc.INFO)
        self.assertIn("86", tc.INFO["prompt.template_catalog"][0])


if __name__ == "__main__":
    unittest.main()
