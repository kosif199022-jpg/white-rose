import unittest

from white_rose.bisub import bisub_compile


class ArabicNumberTest(unittest.TestCase):
    def compare(self, source, target):
        def cue(id_, text):
            return dict(id=id_,text=text,start_s=0,end_s=3)
        return bisub_compile("numbers",[cue("ar",source)],[cue("en",target)],[],3)["pairs"][0]

    def test_localized_arabic_decimal_and_grouping_do_not_change_value(self):
        pair=self.compare("القيمة ١٢٬٣٤٥٫٥٠","Value 12345.50")
        self.assertTrue(pair["numbers_match"])
        self.assertEqual(pair["source_numbers"],["١٢٬٣٤٥٫٥٠"])
        self.assertEqual(pair["target_numbers"],["12345.50"])

    def test_eastern_digits_and_real_differences(self):
        self.assertTrue(self.compare("رقم ۳","Number 3")["numbers_match"])
        self.assertFalse(self.compare("القيمة ١٢٬٣٤٥٫٥٠","Value 12345.05")["numbers_match"])

    def test_invalid_grouping_is_not_silently_reinterpreted(self):
        self.assertFalse(self.compare("القيمة ١٢٬٣٤٫٥٠","Value 1234.50")["numbers_match"])

    def test_negative_is_not_confused_with_positive(self):
        self.assertTrue(self.compare("الفرق −٥","Delta -5")["numbers_match"])
        self.assertFalse(self.compare("الفرق −٥","Delta 5")["numbers_match"])
