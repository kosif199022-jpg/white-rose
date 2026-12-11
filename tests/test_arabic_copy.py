"""اختبارات فحص النص العربي وتشكيل حروفه (white_rose.arabic_copy)."""
import unittest

from white_rose import arabic_copy as ac
from white_rose import core


def findings(plan, code=None):
    out = plan["findings"]
    if code is not None:
        out = [f for f in out if f["code"] == code]
    return out


def one(text, **kw):
    return ac.arabic_copy_plan([text], **kw)


class CopyRuleTests(unittest.TestCase):
    def test_clean_line_ships(self):
        plan = one("اللهم ارزقنا سكينة القلب ونور الطريق")
        self.assertTrue(plan["ok"])
        self.assertEqual(plan["errors"], 0)
        self.assertEqual(plan["warnings"], 0)

    def test_empty_line_is_error(self):
        plan = one("")
        self.assertEqual(len(findings(plan, "empty-line")), 1)
        self.assertEqual(findings(plan, "empty-line")[0]["severity"], "error")
        self.assertFalse(plan["ok"])
        self.assertTrue(one("   ")["findings"])

    def test_tatweel_in_source_is_error(self):
        plan = one("سلا\u0640م عليكم")
        self.assertEqual(len(findings(plan, "tatweel-in-source")), 1)
        self.assertFalse(plan["ok"])

    def test_presentation_forms_are_error(self):
        plan = one("\ufeb3\ufeFC\ufee1")
        self.assertEqual(len(findings(plan, "presentation-forms")), 1)
        self.assertFalse(plan["ok"])

    def test_letter_spacing_arabic_is_error(self):
        plan = one("سلام عليكم", letter_spacing_px=1.5)
        self.assertEqual(len(findings(plan, "letter-spacing-arabic")), 1)
        self.assertFalse(plan["ok"])
        self.assertTrue(one("سلام عليكم", letter_spacing_px=0)["ok"])
        self.assertEqual(findings(one("hello world", letter_spacing_px=2.0),
                                  "letter-spacing-arabic"), [])

    def test_too_fast_to_read_is_error(self):
        plan = ac.arabic_copy_plan([{"text": "كلمة كلمة كلمة كلمة كلمة",
                                     "duration_s": 1.0}])
        self.assertEqual(len(findings(plan, "too-fast-to-read")), 1)
        self.assertFalse(plan["ok"])
        slow = ac.arabic_copy_plan([{"text": "كلمة كلمة كلمة كلمة كلمة",
                                     "start_s": 0.0, "end_s": 3.0}])
        self.assertEqual(findings(slow, "too-fast-to-read"), [])
        self.assertEqual(ac.read_time_s(5), 2.25)
        self.assertEqual(ac.read_time_s(0), 1.5)

    def test_mixed_digits_is_warning(self):
        plan = one("العدد 3 والعدد ٣")
        self.assertEqual(len(findings(plan, "mixed-digits")), 1)
        self.assertEqual(findings(plan, "mixed-digits")[0]["severity"], "warning")
        self.assertTrue(plan["ok"])
        self.assertEqual(findings(one("العدد ٣ فقط"), "mixed-digits"), [])
        self.assertEqual(findings(one("the number 3 only"), "mixed-digits"), [])

    def test_partial_tashkeel_is_warning(self):
        plan = one("سَلَام عليكم")
        self.assertEqual(len(findings(plan, "partial-tashkeel")), 1)
        self.assertTrue(plan["ok"])
        self.assertEqual(findings(one("سَلَامٌ عَلَيْكُمْ"), "partial-tashkeel"), [])
        self.assertEqual(findings(one("سلام عليكم"), "partial-tashkeel"), [])

    def test_bidi_controls_are_warning(self):
        plan = one("سلام\u200f عليكم")
        self.assertEqual(len(findings(plan, "bidi-controls")), 1)
        self.assertTrue(plan["ok"])

    def test_western_punctuation_is_warning(self):
        plan = one("سلام, عليكم")
        self.assertEqual(len(findings(plan, "western-punctuation")), 1)
        self.assertTrue(plan["ok"])
        self.assertEqual(findings(one("سلام، عليكم"), "western-punctuation"), [])
        self.assertEqual(findings(one("hello, world"), "western-punctuation"), [])

    def test_repeated_word_is_warning(self):
        plan = one("قلبي قلبي معك")
        self.assertEqual(len(findings(plan, "repeated-word")), 1)
        self.assertTrue(plan["ok"])
        self.assertEqual(findings(one("قلبي معك قلبي"), "repeated-word"), [])

    def test_double_space_is_warning(self):
        self.assertEqual(len(findings(one("سلام  عليكم"), "double-space")), 1)
        self.assertEqual(len(findings(one(" سلام عليكم"), "double-space")), 1)
        self.assertEqual(findings(one("سلام عليكم"), "double-space"), [])

    def test_report_and_text(self):
        report = ac.arabic_copy_report(one("سلام  سلام"))
        self.assertEqual(report["by_rule"], {"double-space": 1,
                                             "repeated-word": 1})
        self.assertIn("يسلَّم", report["text"])
        bad = ac.arabic_copy_report(one(""))
        self.assertIn("ممنوع التسليم", bad["text"])
        with self.assertRaises(ValueError):
            ac.arabic_copy_check({"kind": "other"})
        with self.assertRaises(ValueError):
            ac.arabic_copy_plan(["x"], letter_spacing_px=-1)


class ShapingTests(unittest.TestCase):
    def test_all_default_probes_pass(self):
        plan = ac.arabic_shaping_conformance_plan()
        self.assertTrue(plan["ok"])
        self.assertEqual(plan["probes"], 15)
        self.assertEqual(plan["passed"], 15)
        self.assertEqual(plan["errors"], 0)
        self.assertEqual(len(plan["word_probes"]), 11)
        self.assertEqual(len(plan["line_break_probes"]), 4)
        self.assertTrue(all(r["passed"]
                            for r in plan["word_probes"] + plan["line_break_probes"]))

    def test_shape_joins_and_ligatures(self):
        self.assertEqual(sorted({ord(c) for c in ac.shape("سلام")["visual"]
                                 if 0xFB50 <= ord(c) <= 0xFEFF}),
                         [0xFEB3, 0xFEE1, 0xFEFC])
        self.assertIn("\uFEFB", ac.shape("لا")["visual"])
        self.assertEqual(ac.shape("مُحَمَّد")["visual"].count("\u064f"), 1)
        self.assertEqual(sum(1 for c in ac.shape("مُحَمَّد")["visual"]
                             if ac._is_diacritic(c)), 4)

    def test_shape_never_shapes_twice(self):
        visual = ac.shape("السلام")["visual"]
        self.assertTrue(ac.is_shaped(visual))
        again = ac.shape(visual)
        self.assertEqual(again["visual"], visual)
        self.assertFalse(again["changed"])

    def test_unsupported_letter_is_reported(self):
        shaped = ac.shape("سلام\u0620")
        self.assertIn("U+0620", shaped["unsupported"])

    def test_wrong_expected_forms_fail(self):
        plan = ac.arabic_shaping_conformance_plan(
            word_probes=[{"word": "سلام", "kind": "joining",
                          "forms": frozenset({0xFEE1})}],
            line_break_probes=[])
        self.assertFalse(plan["ok"])
        self.assertEqual(plan["passed"], 0)
        self.assertEqual(plan["findings"][0]["code"], "joining-form")

    def test_wrong_line_break_fails(self):
        plan = ac.arabic_shaping_conformance_plan(
            word_probes=[],
            line_break_probes=[{"text": "بسم الله الرحمن الرحيم",
                                "max_chars": 42,
                                "lines": ["بسم الله", "الرحمن الرحيم"]}])
        self.assertFalse(plan["ok"])
        self.assertEqual(plan["findings"][0]["code"], "line-break-count")

    def test_wrap_lines_rules(self):
        self.assertEqual(ac.wrap_lines("السلام عليكم ورحمة الله وبركاته", 20),
                         ["السلام عليكم ورحمة", "الله وبركاته"])
        self.assertEqual(ac.wrap_lines("", 20), [])
        self.assertEqual(ac.wrap_lines("كلمة واحدة", 42), ["كلمة واحدة"])

    def test_shaping_report(self):
        report = ac.arabic_shaping_conformance_report(
            ac.arabic_shaping_conformance_plan())
        self.assertEqual(report["by_code"], {})
        self.assertIn("15/15", report["text"])
        self.assertEqual(report["reference"]["harfara_line_breaks"], "19346/19346")
        with self.assertRaises(ValueError):
            ac.arabic_shaping_conformance_check({"kind": "other"})
        with self.assertRaises(ValueError):
            ac.arabic_shaping_conformance_plan(
                word_probes=[{"word": "سلام", "kind": "other",
                              "forms": frozenset({1})}])


class RegistryTests(unittest.TestCase):
    def test_capabilities_registered(self):
        ids = {c["id"] for c in core.capabilities()}
        self.assertIn("text.arabic_copy", ids)
        self.assertIn("text.arabic_shaping", ids)
        self.assertEqual(len(core.HANDLERS), 246)
        for cap in core.capabilities():
            if cap["id"].startswith("text.arabic"):
                self.assertEqual(cap["status"], "implemented_unverified")
                self.assertFalse(cap["external_calls"])

    def test_execute_handlers(self):
        copy = core.execute("text.arabic_copy",
                            {"lines": ["اللهم ارزقنا سكينة القلب"]})
        self.assertTrue(copy["result"]["ok"])
        shaping = core.execute("text.arabic_shaping", {})
        self.assertEqual(shaping["result"]["passed"], 15)
        self.assertTrue(shaping["result"]["ok"])

    def test_plan_picks_arabic_checks(self):
        steps = {s["id"] for s in core.plan("افحص كلمات أغنية عربية قبل العرض")["steps"]}
        self.assertIn("text.arabic_copy", steps)
        steps = {s["id"] for s in core.plan("طابق تشكيل حروف النص العربي")["steps"]}
        self.assertIn("text.arabic_shaping", steps)


if __name__ == "__main__":
    unittest.main()
