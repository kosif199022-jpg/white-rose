"""اختبارات البرومو + برومبت Midjourney (white_rose.promo_mj)."""
import unittest

from white_rose import promo_mj as pm


def good_promo(**over):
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


def good_mj(**over):
    args = {
        "subject": "a girl with a long brown braid in a burgundy coat",
        "details": ["hands raised in prayer"],
        "place": "on a rooftop above a quiet city",
        "light": "warm dawn light, soft golden haze",
        "style": "cinematic illustration, gentle watercolour texture",
        "camera": "85mm lens, shallow depth of field",
        "ratio": "9:16",
        "version": "6.0",
        "stylize": 400,
        "exclude": ["text", "watermark"],
    }
    args.update(over)
    return pm.mj_prompt_plan(**args)


class PromoGoodTests(unittest.TestCase):
    def test_good_promo_passes(self):
        plan = good_promo()
        self.assertTrue(plan["ok"])
        self.assertEqual(plan["findings"], [])
        self.assertIn("علّق بكلمة دعاء", plan["body"])
        self.assertTrue(plan["body"].rstrip().endswith(
            "#دعاء #الوردة_البيضاء"))

    def test_one_word_title_passes_with_image(self):
        # قاعدة 28: عنوان من كلمة يكفي مع صورة قوية.
        plan = good_promo(title="دعاء")
        self.assertTrue(plan["ok"])

    def test_dm_gate(self):
        # قاعدة 26: بوابة رسائل خاصة.
        plan = good_promo(gate="dm")
        self.assertTrue(plan["ok"])
        self.assertIn("رسالتك", plan["ask_line"])

    def test_identity_question_needs_no_keyword(self):
        # قاعدة 29: سؤال هوية بدل البوابة.
        plan = good_promo(gate="identity", keyword="",
                          identity_question="أي حالة أنت اليوم؟")
        self.assertTrue(plan["ok"])
        self.assertIn("أي حالة أنت اليوم؟", plan["ask_line"])

    def test_keyword_case_tolerance(self):
        # قاعدة 30: كلمة البوابة تُقبل بأي حالة أحرف.
        a = good_promo(keyword="DUAA")
        b = good_promo(keyword="duaa")
        self.assertEqual(a["keyword_key"], b["keyword_key"])
        self.assertEqual(a["keyword_key"], "duaa")


class PromoBadTests(unittest.TestCase):
    def _codes(self, plan_or_text):
        return {f["code"] for f in pm.promo_post_check(plan_or_text)
                if f["severity"] == "error"}

    def test_promo_with_link_rejected(self):
        plan = good_promo(extra="شاهد https://example.invalid/x")
        self.assertFalse(plan["ok"])
        self.assertIn("link-or-price", self._codes(plan))

    def test_promo_with_price_rejected(self):
        plan = good_promo(extra="السعر 50 دولار فقط")
        self.assertFalse(plan["ok"])
        self.assertIn("link-or-price", self._codes(plan))

    def test_promo_with_value_in_body_rejected(self):
        plan = good_promo(value_in="body")
        self.assertFalse(plan["ok"])
        self.assertIn("value-exposed", self._codes(plan))

    def test_promo_long_title_rejected(self):
        plan = good_promo(title="عنوان طويل جدًا " * 6)
        self.assertFalse(plan["ok"])
        self.assertIn("title-long", self._codes(plan))

    def test_promo_two_word_keyword_rejected(self):
        plan = good_promo(keyword="دعاء الصباح")
        self.assertFalse(plan["ok"])
        self.assertIn("keyword-hard", self._codes(plan))

    def test_promo_verbatim_repost_rejected(self):
        plan = good_promo(repost_of="منشور الأمس")
        self.assertFalse(plan["ok"])
        self.assertIn("verbatim-repost", self._codes(plan))

    def test_raw_text_with_link_rejected(self):
        text = ("جرّب دعاء الصباح 👇\n"
                "فجر هادئ فوق المدينة\n"
                "علّق بكلمة دعاء\n"
                "https://example.invalid/x\n"
                "#دعاء")
        self.assertIn("link-or-price", self._codes(text))


class MjGoodTests(unittest.TestCase):
    def test_good_mj_passes(self):
        plan = good_mj()
        self.assertTrue(plan["ok"])
        self.assertEqual(plan["findings"], [])
        self.assertEqual(
            plan["prompt"],
            "a girl with a long brown braid in a burgundy coat, "
            "hands raised in prayer, on a rooftop above a quiet city, "
            "warm dawn light, soft golden haze, "
            "cinematic illustration, gentle watercolour texture, "
            "85mm lens, shallow depth of field "
            "--ar 9:16 --v 6.0 --stylize 400 --no text, watermark")

    def test_negation_moved_to_no(self):
        plan = good_mj(subject="a lighthouse keeper, not photorealistic")
        self.assertIn("photorealistic", plan["exclude"])
        self.assertNotIn("not photorealistic", plan["text"])
        self.assertTrue(plan["ok"])

    def test_version_permutations(self):
        plan = good_mj(version=None, versions=["6.0", "5.2"])
        self.assertEqual(len(plan["variants"]), 2)
        self.assertIn("--v 6.0", plan["variants"][0])
        self.assertIn("--v 5.2", plan["variants"][1])
        self.assertNotIn("--v 5.2", plan["variants"][0])

    def test_slots_filled(self):
        plan = good_mj(subject="a [character] at dawn",
                       slots={"character": "white rose"})
        self.assertTrue(plan["text"].startswith("a white rose at dawn"))

    def test_handlers_wired(self):
        self.assertEqual(set(pm.HANDLERS),
                         {"prompt.promo_post", "prompt.mj_prompt"})
        self.assertEqual(set(pm.INFO), set(pm.HANDLERS))
        rep = pm.HANDLERS["prompt.mj_prompt"](
            {"subject": "a white rose at dawn",
             "aspect_ratio": "9:16", "version": "6.0"})
        self.assertTrue(rep["ok"])


class MjBadTests(unittest.TestCase):
    def _codes(self, plan_or_text):
        return {f["code"] for f in pm.mj_prompt_check(plan_or_text)
                if f["severity"] == "error"}

    def test_mj_without_version_rejected(self):
        plan = good_mj(version=None)
        self.assertFalse(plan["ok"])
        self.assertIn("version-missing", self._codes(plan))

    def test_mj_without_ar_rejected(self):
        plan = good_mj(ratio=None)
        self.assertFalse(plan["ok"])
        self.assertIn("ar-missing", self._codes(plan))

    def test_mj_negation_outside_no_rejected(self):
        text = ("a lighthouse keeper, not photorealistic "
                "--ar 4:5 --v 6.0")
        self.assertIn("negation-in-text", self._codes(text))

    def test_mj_params_out_of_order_rejected(self):
        text = "a white rose at dawn --v 6.0 --ar 9:16"
        self.assertIn("params-out-of-order", self._codes(text))

    def test_mj_procedural_rejected(self):
        with self.assertRaises(ValueError):
            good_mj(details=["use the reference for the colour"])

    def test_mj_unfilled_slot_rejected(self):
        with self.assertRaises(ValueError):
            good_mj(subject="a [character] at dawn")

    def test_mj_stylize_out_of_range_rejected(self):
        with self.assertRaises(ValueError):
            good_mj(stylize=1500)


if __name__ == "__main__":
    unittest.main()
