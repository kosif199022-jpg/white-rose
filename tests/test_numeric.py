"""اختبارات المساعدات الرقمية المشتركة (تدقيق
2026-12-10 مقابل شريحة القلم audit duplicate
numeric helpers collapse حتى 27a81df): النكهات
ليست قابلة للتبادل، والنسخ المطابقة المطوية
أسماء مستعارة للمساعد المشترك نفسه."""
import math
import unittest

from white_rose import (auto_grade, cohereasr, ctcdecode,
                        grade_lut, inklayer, jaisasr,
                        kinetic_text, lyric_anchor, numeric,
                        phonepost, snapwords, subalign,
                        text_on_path, vad_gate, word_caption)


class NumericFlavourTests(unittest.TestCase):
    def test_loose_accepts_strings_and_bools(self):
        self.assertEqual(numeric.gate_num("2.5"), 2.5)
        self.assertEqual(numeric.gate_num(True), 1.0)
        self.assertIsNone(numeric.gate_num("nope"))
        self.assertEqual(numeric.gate_num(None, 0.0), 0.0)

    def test_strict_rejects_bool_and_string(self):
        self.assertEqual(numeric.gate_num_strict(3), 3.0)
        self.assertIsNone(numeric.gate_num_strict(True))
        self.assertIsNone(numeric.gate_num_strict("3"))

    def test_required_raises_but_passes_inf(self):
        self.assertEqual(
            numeric.gate_num_required(2, "x"), 2.0)
        self.assertEqual(
            numeric.gate_num_required(math.inf, "x"),
            math.inf)
        with self.assertRaisesRegex(ValueError,
                                    "x must be a number"):
            numeric.gate_num_required(True, "x")

    def test_finite_raises_on_inf_and_nan(self):
        self.assertEqual(
            numeric.gate_num_finite(2, "x"), 2.0)
        with self.assertRaisesRegex(ValueError,
                                    "x must be finite"):
            numeric.gate_num_finite(math.nan, "x")
        with self.assertRaisesRegex(ValueError,
                                    "x must be a number"):
            numeric.gate_num_finite("2", "x")

    def test_predicates(self):
        self.assertTrue(numeric.gate_is_num(2.5))
        self.assertTrue(numeric.gate_is_num(math.inf))
        self.assertFalse(numeric.gate_is_num(True))
        self.assertFalse(numeric.gate_is_num("2.5"))
        self.assertTrue(numeric.gate_is_finite_num(2.5))
        self.assertFalse(
            numeric.gate_is_finite_num(math.inf))
        self.assertFalse(numeric.gate_is_finite_num(True))


class NumericAliasTests(unittest.TestCase):
    def test_collapsed_copies_are_the_shared_helper(self):
        for module in (auto_grade, grade_lut, inklayer,
                       word_caption):
            self.assertIs(module._num, numeric.gate_is_num)
        for module in (kinetic_text, lyric_anchor,
                       text_on_path, vad_gate):
            self.assertIs(module._num,
                          numeric.gate_is_finite_num)
        for module in (cohereasr, ctcdecode, jaisasr):
            self.assertIs(module._number,
                          numeric.gate_is_finite_num)
        for module in (phonepost, snapwords, subalign):
            self.assertIs(module._num,
                          numeric.gate_num_finite)


if __name__ == "__main__":
    unittest.main()
