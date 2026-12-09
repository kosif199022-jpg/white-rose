"""اختبارات استيراد LRC (white_rose.lrc)."""
import unittest

from white_rose import kinetic_words as kw
from white_rose import lrc

PLAIN = """[ti:دعاء تركيبي]
[00:01.00]يا رب اغفر لي
[00:03.50]وارحمني واهدني
"""

ENHANCED = """[ti:دعاء تركيبي]
[00:01.00]<00:01.00>يا <00:01.60>رب <00:02.10>اغفر <00:02.80>لي
[00:03.50]<00:03.50>وارحمني <00:04.20>واهدني <00:05.00>يا <00:05.40>كريم
[00:06.00]
"""

ENHANCED_OPEN = """[00:01.00]<00:01.00>يا <00:01.60>رب
[00:03.50]<00:03.50>وارحمني <00:04.20>واهدني
"""

DIACRITICS = """[00:01.00]<00:01.00>يَا <00:01.60>رَبِّ <00:02.10>اغْفِرْ <00:02.80>لِي
[00:03.50]
"""


class PlainTests(unittest.TestCase):
    def test_plain_valid(self):
        plan = lrc.lrc_plan(PLAIN)
        self.assertEqual(plan["mode"], "plain")
        self.assertEqual(plan["line_count"], 2)
        self.assertEqual(plan["word_count"], 6)
        self.assertEqual(plan["timed_words"], 0)
        self.assertEqual(plan["untimed_words"], 6)
        self.assertEqual(plan["lines"][0]["start"], 1.0)
        self.assertEqual(plan["lines"][0]["end"], 3.5)
        self.assertIsNone(plan["lines"][1]["end"])
        self.assertEqual(plan["lines"][0]["words"][0]["word"], "يا")
        self.assertIsNone(plan["lines"][0]["words"][0]["start"])

    def test_plain_check_warns_no_word_times_but_ships(self):
        plan = lrc.lrc_plan(PLAIN)
        check = lrc.lrc_check(plan)
        self.assertTrue(check["ok"])
        self.assertTrue(any(f["code"] == "plain-lrc-no-word-times"
                            for f in check["findings"]))

    def test_plain_repeated_tag_expands(self):
        plan = lrc.lrc_plan("[00:01.00][00:05.00]سلام\n")
        self.assertEqual(plan["line_count"], 2)
        self.assertEqual(plan["lines"][0]["text"], "سلام")
        self.assertEqual(plan["lines"][1]["start"], 5.0)

    def test_plain_line_without_timestamp_rejected(self):
        with self.assertRaises(ValueError):
            lrc.lrc_plan("[00:01.00]سلام\nبلا وسم\n")

    def test_plain_timestamp_only_line_rejected(self):
        with self.assertRaises(ValueError):
            lrc.lrc_plan("[00:01.00]\n")


class EnhancedTests(unittest.TestCase):
    def test_enhanced_words_timed(self):
        plan = lrc.lrc_plan(ENHANCED)
        self.assertEqual(plan["mode"], "enhanced")
        self.assertEqual(plan["line_count"], 2)
        self.assertEqual(plan["word_count"], 8)
        self.assertEqual(plan["timed_words"], 8)
        self.assertEqual(plan["dropped_open_words"], 0)
        self.assertEqual(plan["duration_s"], 6.0)
        words = plan["word_times"]
        self.assertEqual(words[0], {"word": "يا", "start": 1.0,
                                    "end": 1.6})
        self.assertEqual(words[3], {"word": "لي", "start": 2.8,
                                    "end": 3.5})
        self.assertEqual(words[-1], {"word": "كريم", "start": 5.4,
                                     "end": 6.0})
        self.assertEqual(plan["lines"][0]["end"], 3.5)

    def test_enhanced_clean_plan_ships(self):
        report = lrc.lrc_report(lrc.lrc_plan(ENHANCED))
        self.assertEqual(report["capability"], "edit.lrc_import")
        self.assertTrue(report["ok"])
        self.assertEqual(report["errors"], 0)
        self.assertIn("8 كلمة", report["text"])

    def test_open_final_word_dropped_and_warned(self):
        plan = lrc.lrc_plan(ENHANCED_OPEN)
        self.assertEqual(plan["dropped_open_words"], 1)
        self.assertEqual(plan["timed_words"], 3)
        self.assertIsNone(plan["lines"][-1]["words"][-1]["end"])
        check = lrc.lrc_check(plan)
        self.assertTrue(check["ok"])
        self.assertTrue(any(f["code"] == "open-final-word"
                            for f in check["findings"]))

    def test_out_of_order_word_rejected(self):
        bad = ("[00:01.00]<00:01.00>يا <00:00.50>رب\n"
               "[00:03.50]\n")
        with self.assertRaises(ValueError):
            lrc.lrc_plan(bad)

    def test_out_of_order_line_rejected(self):
        bad = ("[00:03.50]<00:03.50>وارحمني\n"
               "[00:01.00]<00:01.00>يا\n[00:05.00]\n")
        with self.assertRaises(ValueError):
            lrc.lrc_plan(bad)

    def test_word_without_time_rejected(self):
        # سطر عادي داخل ملف محسّن: كلماته بلا وسوم أوقات.
        bad = ("[00:01.00]<00:01.00>يا <00:01.60>رب\n"
               "[00:03.50]وارحمني واهدني\n")
        with self.assertRaises(ValueError):
            lrc.lrc_plan(bad)

    def test_text_before_first_word_tag_rejected(self):
        bad = "[00:01.00]يا <00:01.00>رب\n[00:03.50]\n"
        with self.assertRaises(ValueError):
            lrc.lrc_plan(bad)

    def test_word_tag_without_text_rejected(self):
        bad = "[00:01.00]<00:01.00> <00:01.60>رب\n[00:03.50]\n"
        with self.assertRaises(ValueError):
            lrc.lrc_plan(bad)

    def test_repeated_line_tags_rejected_in_enhanced(self):
        bad = "[00:01.00][00:02.00]<00:01.00>يا\n[00:03.50]\n"
        with self.assertRaises(ValueError):
            lrc.lrc_plan(bad)

    def test_closing_with_no_previous_line_rejected(self):
        with self.assertRaises(ValueError):
            lrc.lrc_plan("[00:06.00]\n")

    def test_word_too_short_is_error(self):
        fast = ("[00:01.00]<00:01.00>يا <00:01.05>رب\n"
                "[00:03.50]\n")
        plan = lrc.lrc_plan(fast)
        check = lrc.lrc_check(plan)
        self.assertFalse(check["ok"])
        self.assertTrue(any(f["code"] == "word-too-short"
                            for f in check["findings"]))


class BlankCommentDiacriticsTests(unittest.TestCase):
    def test_empty_and_comment_and_metadata_lines_skipped(self):
        text = ("\n# تعليق تجريبي\n[ti:عنوان]\n[ar:مؤلف]\n"
                "[00:01.00]سلام\n\n# تعليق آخر\n[00:03.00]عليكم\n")
        plan = lrc.lrc_plan(text)
        self.assertEqual(plan["line_count"], 2)
        self.assertEqual(plan["lines"][0]["text"], "سلام")

    def test_arabic_diacritics_preserved(self):
        plan = lrc.lrc_plan(DIACRITICS)
        words = [w["word"] for w in plan["word_times"]]
        self.assertEqual(words, ["يَا", "رَبِّ", "اغْفِرْ", "لِي"])
        self.assertEqual(plan["word_times"][1]["start"], 1.6)

    def test_empty_file_rejected(self):
        with self.assertRaises(ValueError):
            lrc.lrc_plan("\n# فقط تعليق\n")


class HandlerAndBridgeTests(unittest.TestCase):
    def test_handler_registered_and_runs(self):
        result = lrc.HANDLERS["edit.lrc_import"](
            {"lrc_text": ENHANCED})
        self.assertEqual(result["capability"], "edit.lrc_import")
        self.assertTrue(result["ok"])
        self.assertEqual(result["timed_words"], 8)

    def test_handler_bad_payload_rejected(self):
        with self.assertRaises(ValueError):
            lrc.HANDLERS["edit.lrc_import"]({})
        with self.assertRaises(ValueError):
            lrc.HANDLERS["edit.lrc_import"]({"lrc_text": 42})

    def test_info_names_capability(self):
        self.assertIn("edit.lrc_import", lrc.INFO)
        purpose, inputs = lrc.INFO["edit.lrc_import"]
        self.assertIn("LRC", purpose)
        self.assertEqual(inputs, "lrc_text")

    def test_kinetic_bridge_feeds_kinetic_words(self):
        plan = lrc.lrc_plan(ENHANCED)
        lines = lrc.lrc_to_kinetic_lines(plan)
        self.assertEqual(len(lines), 2)
        kinetic = kw.kinetic_words_plan(lines)
        self.assertEqual(len(kinetic["words"]), 8)
        self.assertEqual(kinetic["words"][0]["w"], "يا")

    def test_plain_bridge_is_empty_no_guessing(self):
        plan = lrc.lrc_plan(PLAIN)
        self.assertEqual(lrc.lrc_to_kinetic_lines(plan), [])


if __name__ == "__main__":
    unittest.main()
