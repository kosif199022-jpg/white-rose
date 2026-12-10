"""اختبارات قواعد البرومو 26-31 (white_rose.promo_mj)."""
import unittest

from white_rose import promo_mj as pm


def promo(**over):
    args = {
        "title": "جرّب دعاء الصباح 👇",
        "image": "من سلسلة الدعاء: فجر هادئ فوق سطوح المدينة",
        "value": "برومبت صورة الغلاف الكامل في أول تعليق",
        "gate": "comment",
        "keyword": "دعاء",
        "hashtags": ("#دعاء", "#الوردة_البيضاء"),
        "series": "سلسلة الدعاء",
        "signature": "#الوردة_البيضاء",
    }
    args.update(over)
    return pm.promo_post_plan(**args)


def codes(plan):
    return {f["code"] for f in plan["findings"]}


class Rule26DmGateTests(unittest.TestCase):
    def test_dm_is_top_comment_gate(self):
        self.assertEqual(pm.promo_gate_rank("dm"), 1)
        self.assertLess(pm.promo_gate_rank("dm"),
                        pm.promo_gate_rank("comment"))
        self.assertEqual(promo(gate="dm")["gate_comment_rank"], 1)

    def test_dm_gate_must_name_the_message(self):
        plan = promo(gate="dm", ask_line="علّق بكلمة دعاء")
        self.assertFalse(plan["ok"])
        self.assertIn("dm-gate-unstated", codes(plan))

    def test_dm_gate_named_passes(self):
        self.assertTrue(promo(gate="dm")["ok"])

    def test_bad_gate_rank_rejected(self):
        with self.assertRaises(ValueError):
            pm.promo_gate_rank("email")


class Rule27SeriesTests(unittest.TestCase):
    def test_series_name_present_passes(self):
        self.assertTrue(promo()["ok"])

    def test_series_name_missing_warns(self):
        plan = promo(series="سلسلة الليل")
        self.assertIn("named-thing-missing", codes(plan))

    def test_series_spelling_variant_counts(self):
        # ة/ه في اسم السلسلة لا تُخفيه عن الفحص.
        plan = promo(image="من سلسله الدعاء: فجر هادئ")
        self.assertNotIn("named-thing-missing", codes(plan))


class Rule28OneWordTests(unittest.TestCase):
    def test_one_word_with_image_passes(self):
        self.assertTrue(promo(title="دعاء")["ok"])

    def test_one_word_without_image_warns(self):
        plan = promo(title="دعاء", has_image=False)
        self.assertIn("one-word-no-image", codes(plan))


class Rule29IdentityTests(unittest.TestCase):
    def test_identity_question_passes_without_keyword(self):
        plan = promo(gate="identity", keyword="",
                     identity_question="أي حالة أنت اليوم؟")
        self.assertTrue(plan["ok"])

    def test_identity_with_keyword_is_competing_ask(self):
        plan = promo(gate="identity",
                     identity_question="أي حالة أنت اليوم؟")
        self.assertFalse(plan["ok"])
        self.assertIn("identity-with-keyword", codes(plan))

    def test_identity_must_be_a_question(self):
        plan = promo(gate="identity", keyword="",
                     identity_question="حالتك اليوم")
        self.assertIn("identity-not-question", codes(plan))


class Rule30KeywordSpellingTests(unittest.TestCase):
    def test_tolerant_matches(self):
        for comment in ("دعاء", "دُعَاء", "دعــاء", "دعاءا",
                        "من فضلك دعاء", "DUAA"):
            keyword = "duaa" if comment == "DUAA" else "دعاء"
            self.assertTrue(pm.keyword_matches(comment, keyword),
                            comment)
        self.assertTrue(pm.keyword_matches("صوره", "صورة"))
        self.assertTrue(pm.keyword_matches("امل", "أمل"))
        self.assertTrue(pm.keyword_matches("سلامم", "سلام"))

    def test_non_matches(self):
        self.assertFalse(pm.keyword_matches("كلمة أخرى", "دعاء"))
        self.assertFalse(pm.keyword_matches("", "دعاء"))
        self.assertFalse(pm.keyword_matches("دعاء", ""))

    def test_keyword_key_folds_variants(self):
        self.assertEqual(pm.promo_post_plan(
            "جرّب 👇", keyword="صورة")["keyword_key"], "صوره")


class Rule31HookTypoTests(unittest.TestCase):
    def test_hook_typo_still_hooks(self):
        for title in ("علقق دعاء الصباح", "commet for the prompt",
                      "جررب دعاء الصباح"):
            plan = promo(title=title, ask_line="علّق بكلمة دعاء")
            self.assertNotIn("hook-weak", codes(plan), title)

    def test_no_hook_still_weak(self):
        plan = promo(title="صباح هادئ فوق المدينة",
                     ask_line="علّق بكلمة دعاء")
        self.assertIn("hook-weak", codes(plan))

    def test_rules_data_covers_26_to_31(self):
        self.assertEqual(sorted(pm.PROMO_RULES_26_31),
                         [26, 27, 28, 29, 30, 31])


if __name__ == "__main__":
    unittest.main()
