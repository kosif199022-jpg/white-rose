"""اختبارات ضبط السطور العربية بالكشيدة (white_rose.arabic_justify)."""
import hashlib
import json
import os
import unittest

from white_rose import arabic_justify as aj
from white_rose.arabic_copy import TATWEEL

DEMO_PATH = os.path.join(os.path.dirname(__file__), "..", "examples",
                         "arabic_justify_demo.json")


def _diacritics(text):
    return sum(1 for ch in text if "\u064b" <= ch <= "\u0655"
               or ch == "\u0670")


class SlotsTests(unittest.TestCase):
    def test_slot_after_joining_letter_only(self):
        self.assertEqual(aj.kashida_slots("سلام"), [1])
        self.assertEqual(aj.kashida_slots("باب"), [1])
        self.assertEqual(aj.kashida_slots("نور"), [1])

    def test_no_slot_after_non_joining_letter(self):
        # د/ر/ا تربط السابق فقط: لا تطويل بعدها أبدًا.
        self.assertEqual(aj.kashida_slots("دار"), [])
        self.assertEqual(aj.kashida_slots("رأيت"), [3])  # بعد الياء فقط
        self.assertEqual(aj.kashida_slots("باب"), [1])  # لا موضع بعد الألف

    def test_no_slot_inside_lam_alef(self):
        self.assertEqual(aj.kashida_slots("لا"), [])
        slots = aj.kashida_slots("السلام")
        self.assertEqual(slots, [2, 3])
        # اللام قبل الألف في موضع 3: لو كان بعدها موضع لكان 4.
        self.assertNotIn(4, slots)

    def test_slots_skip_diacritics(self):
        # الكشيدة بعد الحرف وحركاته، لا بينهما.
        self.assertEqual(aj.kashida_slots("مُحَمَّد"), [2, 4, 7])
        self.assertEqual(aj.kashida_slots("كتاب"), [1, 2])
        self.assertEqual(aj.kashida_slots("بسم"), [1, 2])
        self.assertEqual(aj.kashida_slots("الله"), [2, 3])

    def test_slots_never_at_word_edges(self):
        for word in ["سلام", "السلام", "مُحَمَّد", "كتاب", "قلب"]:
            slots = aj.kashida_slots(word)
            self.assertNotIn(0, slots)
            self.assertNotIn(len(word), slots)


class JustifyTests(unittest.TestCase):
    def test_basic_justification_reaches_target(self):
        plan = aj.justify_arabic_line("سلام", 7)
        self.assertEqual(plan["text"], "س" + TATWEEL * 3 + "لام")
        self.assertEqual(plan["kashida_count"], 3)
        self.assertEqual(plan["width"], 7.0)
        self.assertEqual(plan["natural_width"], 4.0)
        self.assertTrue(plan["justified"])
        self.assertIsNone(plan["reason"])

    def test_distribution_is_even(self):
        plan = aj.justify_arabic_line("السلام عليكم", 20)
        self.assertTrue(plan["justified"])
        self.assertEqual(plan["kashida_count"], 8)
        self.assertEqual(plan["slot_counts"], [[2, 2], [1, 1, 1, 1]])
        dist = plan["distribution"]
        self.assertEqual(dist["total_slots"], 6)
        self.assertTrue(dist["even"])
        self.assertLessEqual(dist["max"] - dist["min"], 1)
        self.assertEqual(sum(w["kashidas"] for w in plan["per_word"]),
                         plan["kashida_count"])

    def test_no_kashida_at_word_edges(self):
        for line, target in [("سلام", 7), ("السلام عليكم", 20),
                             ("بسم الله الرحمن الرحيم", 40),
                             ("مُحَمَّد", 12)]:
            plan = aj.justify_arabic_line(line, target)
            for word in plan["text"].split(" "):
                self.assertFalse(word.startswith(TATWEEL), word)
                self.assertFalse(word.endswith(TATWEEL), word)

    def test_longer_than_target_returned_as_is(self):
        plan = aj.justify_arabic_line("السلام عليكم", 5)
        self.assertEqual(plan["text"], "السلام عليكم")
        self.assertEqual(plan["kashida_count"], 0)
        self.assertFalse(plan["justified"])
        self.assertEqual(plan["reason"], "cannot_justify")

    def test_empty_and_whitespace_lines_are_safe(self):
        for line in ["", "   ", "\t"]:
            plan = aj.justify_arabic_line(line, 10)
            self.assertEqual(plan["text"], line)
            self.assertEqual(plan["kashida_count"], 0)
            self.assertFalse(plan["justified"])
            self.assertEqual(plan["reason"], "empty")

    def test_latin_text_is_safe_and_unchanged(self):
        plan = aj.justify_arabic_line("hello world", 20)
        self.assertEqual(plan["text"], "hello world")
        self.assertEqual(plan["kashida_count"], 0)
        self.assertFalse(plan["justified"])
        self.assertEqual(plan["reason"], "no_slots")

    def test_mixed_text_justifies_arabic_only(self):
        plan = aj.justify_arabic_line("سلام hello", 12)
        self.assertTrue(plan["justified"])
        self.assertEqual(plan["kashida_count"], 2)
        words = plan["text"].split(" ")
        self.assertEqual(words[1], "hello")  # اللاتينية بلا تطويل
        self.assertNotIn(TATWEEL, words[1])

    def test_tiny_target_and_exact_target(self):
        tiny = aj.justify_arabic_line("سلام", 1)
        self.assertEqual(tiny["reason"], "cannot_justify")
        self.assertEqual(tiny["text"], "سلام")
        exact = aj.justify_arabic_line("سلام", 4)
        self.assertTrue(exact["justified"])
        self.assertEqual(exact["kashida_count"], 0)
        self.assertEqual(exact["text"], "سلام")

    def test_deterministic_and_idempotent(self):
        a = aj.justify_arabic_line("السلام عليكم", 20)
        b = aj.justify_arabic_line("السلام عليكم", 20)
        self.assertEqual(a, b)
        again = aj.justify_arabic_line(a["text"], 20)
        self.assertEqual(again["text"], a["text"])
        self.assertEqual(again["kashida_count"], a["kashida_count"])

    def test_existing_tatweel_is_stripped_first(self):
        stretched = "س" + TATWEEL * 3 + "لام"
        plan = aj.justify_arabic_line(stretched, 7)
        self.assertEqual(plan["stripped_tatweel"], 3)
        self.assertEqual(plan["text"], stretched)
        self.assertEqual(plan["kashida_count"], 3)

    def test_custom_measure_is_used(self):
        # قياس يضاعف كل حرف: العجز بوحداته لا بعدّ الأحرف.
        doubled = lambda t: float(len(t)) * 2.0
        plan = aj.justify_arabic_line("سلام", 15, measure=doubled)
        self.assertEqual(plan["measure"], "custom")
        self.assertEqual(plan["natural_width"], 8.0)
        # العجز 7 وحدات، والتطويل وحدتان: ceil(7/2) = 4 تطويلات.
        self.assertEqual(plan["kashida_count"], 4)
        self.assertEqual(plan["width"], 16.0)
        self.assertTrue(plan["justified"])

    def test_per_slot_cap_binds_before_target(self):
        plan = aj.justify_arabic_line("سلام", 100)
        self.assertEqual(plan["kashida_count"], 6)  # وصلة واحدة × 6
        self.assertEqual(plan["slot_counts"], [[6]])
        self.assertFalse(plan["justified"])
        self.assertEqual(plan["reason"], "cap_reached")

    def test_diacritics_survive_justification(self):
        plan = aj.justify_arabic_line("مُحَمَّد", 12)
        self.assertTrue(plan["justified"])
        self.assertEqual(plan["kashida_count"], 8)
        self.assertEqual(_diacritics(plan["text"]), 4)
        self.assertEqual(plan["text"].replace(TATWEEL, ""), "مُحَمَّد")

    def test_measure_ignoring_tatweel_is_reported(self):
        blind = lambda t: float(len(t.replace(TATWEEL, "")))
        plan = aj.justify_arabic_line("سلام", 7, measure=blind)
        self.assertEqual(plan["text"], "سلام")
        self.assertEqual(plan["kashida_count"], 0)
        self.assertFalse(plan["justified"])
        self.assertEqual(plan["reason"], "measure_ignores_tatweel")

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            aj.justify_arabic_line(42, 10)
        with self.assertRaises(ValueError):
            aj.justify_arabic_line("سلام", 0)
        with self.assertRaises(ValueError):
            aj.justify_arabic_line("سلام", -5)
        with self.assertRaises(ValueError):
            aj.justify_arabic_line("سلام", "wide")
        with self.assertRaises(ValueError):
            aj.justify_arabic_line("سلام", 10, measure=7)


class CheckReportTests(unittest.TestCase):
    def test_check_passes_valid_plan(self):
        plan = aj.justify_arabic_line("السلام عليكم", 20)
        check = aj.arabic_justify_check(plan)
        self.assertTrue(check["ok"], check["findings"])
        self.assertEqual(check["errors"], 0)
        report = aj.arabic_justify_report(plan)
        self.assertEqual(report["capability"], "text.arabic_justify")
        self.assertTrue(report["ok"])
        self.assertIn("8 كشيدة", report["text"])

    def test_check_flags_kashida_at_word_start(self):
        plan = aj.justify_arabic_line("سلام", 7)
        tampered = dict(plan)
        tampered["text"] = TATWEEL + plan["text"]
        tampered["kashida_count"] = plan["kashida_count"] + 1
        check = aj.arabic_justify_check(tampered)
        self.assertFalse(check["ok"])
        self.assertTrue(any(f["code"] == "bad-slot"
                            for f in check["findings"]))

    def test_check_warns_but_passes_cannot_justify(self):
        plan = aj.justify_arabic_line("سلام", 2)
        check = aj.arabic_justify_check(plan)
        self.assertTrue(check["ok"])
        self.assertTrue(any(f["code"] == "cannot-justify"
                            for f in check["findings"]))

    def test_check_rejects_non_plan(self):
        with self.assertRaises(ValueError):
            aj.arabic_justify_check({"kind": "other"})

    def test_handler_registered_and_runs(self):
        result = aj.HANDLERS["text.arabic_justify"](
            {"text": "سلام", "target_width": 7})
        self.assertEqual(result["capability"], "text.arabic_justify")
        self.assertTrue(result["ok"])
        self.assertEqual(result["kashida_count"], 3)

    def test_handler_bad_payload_rejected(self):
        with self.assertRaises(ValueError):
            aj.HANDLERS["text.arabic_justify"]({})
        with self.assertRaises(ValueError):
            aj.HANDLERS["text.arabic_justify"]({"text": "سلام"})
        with self.assertRaises(ValueError):
            aj.HANDLERS["text.arabic_justify"](
                {"text": "سلام", "target_width": 0})

    def test_info_names_capability(self):
        self.assertIn("text.arabic_justify", aj.INFO)
        purpose, inputs = aj.INFO["text.arabic_justify"]
        self.assertIn("كشيدة", purpose)
        self.assertIn("target_width", inputs)

    def test_demo_hash_verifies(self):
        with open(DEMO_PATH, encoding="utf-8") as fh:
            demo = json.load(fh)
        canonical = json.dumps(demo["cases"], sort_keys=True,
                               ensure_ascii=False,
                               separators=(",", ":")).encode("utf-8")
        self.assertEqual(demo["demo_sha256"],
                         hashlib.sha256(canonical).hexdigest())


if __name__ == "__main__":
    unittest.main()
