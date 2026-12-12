"""اختبارات بوابة الإملاء العربي film.arabic_spell (دلتا القلم 7ba084c)."""

import unittest

from white_rose import arabic_spelling, core

LEXICON = (
    "اللهم ارزقنا نورا في القلوب يا رب اشرح لي صدري ويسر "
    "أمري واجعل يومنا وبركة ورحمة وسلاما على أهلنا جميعا"
).split()
TEXT = (
    "اللهم ارزقنا نورا في القلوب يا رب اشرح لي صدرى ويسر "
    "امرى واجعل يومنا نورا وبركة ورحمة وسلاما على أهلنا "
    "جميعا كده")


def bundle(**over):
    base = {
        "film": {"name": "dua-reel-v3"},
        "source": {"text": TEXT, "lexicon_size": len(LEXICON)},
        "protected": ["كده"],
        "measured": arabic_spelling.arabic_spell_fix(
            TEXT, LEXICON, protected=["كده"]),
    }
    base.update(over)
    return base


def codes(plan):
    return [f["code"] for f in plan["findings"]]


class DistanceTests(unittest.TestCase):
    def test_identical_is_zero(self):
        self.assertEqual(
            arabic_spelling.arabic_spell_distance("سلام", "سلام"),
            0.0)

    def test_confusable_letters_cheap(self):
        self.assertEqual(
            arabic_spelling.arabic_spell_distance("صدرى", "صدري"),
            0.3)
        self.assertEqual(
            arabic_spelling.arabic_spell_distance("رحمه", "رحمة"),
            0.3)

    def test_hamza_and_yaa_stack(self):
        self.assertEqual(
            arabic_spelling.arabic_spell_distance("امرى", "أمري"),
            0.6)

    def test_transposition(self):
        self.assertEqual(
            arabic_spelling.arabic_spell_distance("قلب", "قبل"),
            0.6)

    def test_unrelated_edit_full_cost(self):
        self.assertEqual(
            arabic_spelling.arabic_spell_distance("نور", "نار"),
            1.0)


class FixTests(unittest.TestCase):
    def test_real_correction_past_margin(self):
        m = arabic_spelling.arabic_spell_fix(
            TEXT, LEXICON, protected=["كده"])
        self.assertEqual(m["status"], "completed")
        self.assertIn("صدري", m["corrected"])
        self.assertIn("أمري", m["corrected"])
        self.assertEqual(
            [(c["from"], c["to"]) for c in m["changes"]],
            [("صدرى", "صدري"), ("امرى", "أمري")])
        self.assertEqual(m["uncertain"], [])
        self.assertEqual(m["words"], 22)
        self.assertEqual(m["protected_kept"], 1)

    def test_protected_dialect_untouched(self):
        m = arabic_spelling.arabic_spell_fix(
            "كده تمام", ["هكذا", "تمام"], protected=["كده"])
        self.assertEqual(m["corrected"], "كده تمام")
        self.assertEqual(m["changes"], [])
        self.assertEqual(m["protected_kept"], 1)

    def test_in_lexicon_and_short_words_untouched(self):
        m = arabic_spelling.arabic_spell_fix(
            "في نورا", LEXICON)
        self.assertEqual(m["corrected"], "في نورا")
        self.assertEqual(m["changes"], [])
        self.assertEqual(m["uncertain"], [])

    def test_no_candidate_kept_and_reported(self):
        m = arabic_spelling.arabic_spell_fix(
            TEXT + " زقزقة", LEXICON, protected=["كده"])
        self.assertIn("زقزقة", m["corrected"])
        self.assertEqual(len(m["uncertain"]), 1)
        self.assertEqual(m["uncertain"][0]["word"], "زقزقة")
        self.assertEqual(m["uncertain"][0]["reason"],
                         "no candidate in budget")

    def test_thin_margin_kept_verbatim(self):
        # مرشحان متقاربان: لا تبديل بلا هامش معاير.
        m = arabic_spelling.arabic_spell_fix(
            "امرى", ["أمري", "إمري"])
        self.assertEqual(m["corrected"], "امرى")
        self.assertEqual(m["changes"], [])
        self.assertEqual(len(m["uncertain"]), 1)
        self.assertIn("margin", m["uncertain"][0]["reason"])

    def test_punctuation_and_spacing_preserved(self):
        m = arabic_spelling.arabic_spell_fix(
            "اشرح لي صدرى، ويسر امرى!", LEXICON)
        self.assertEqual(m["corrected"],
                         "اشرح لي صدري، ويسر أمري!")

    def test_candidates_sorted_and_capped(self):
        cands = arabic_spelling.arabic_spell_candidates(
            "امرى", LEXICON)
        self.assertEqual(cands[0]["word"], "أمري")
        self.assertLessEqual(len(cands), 8)
        costs = [c["cost"] for c in cands]
        self.assertEqual(costs, sorted(costs))

    def test_custom_margin_and_cost(self):
        m = arabic_spelling.arabic_spell_fix(
            TEXT, LEXICON, protected=["كده"], max_cost=0.1)
        self.assertEqual(m["changes"], [])
        self.assertEqual(len(m["uncertain"]), 2)


class GateTests(unittest.TestCase):
    def test_good_bundle_ready(self):
        plan = arabic_spelling.arabic_spell_plan(bundle())
        self.assertEqual(plan["findings"], [])
        self.assertTrue(plan["arabic_spell_ready"])
        self.assertTrue(plan["arabic_spell_verified"])
        self.assertTrue(plan["complete"])
        self.assertEqual(plan["facts"]["words"], 22)
        self.assertEqual(plan["facts"]["changed"], 2)
        self.assertEqual(plan["facts"]["max_cost_used"], 0.6)
        self.assertEqual(plan["facts"]["min_margin"], 1.4)

    def test_bad_bundle_eight_errors(self):
        measured = {
            "status": "failed",
            "original": "كده صدرى امرى نورا",
            "corrected": "هكذا صدري أمري ضياء",
            "changes": [
                {"index": 0, "from": "كده", "to": "هكذا",
                 "cost": 2.0, "margin": 0.1, "candidates": []},
                {"index": 1, "from": "صدرى", "to": "صدري",
                 "cost": 0.3, "margin": 1.0, "candidates": []}],
            "uncertain": [], "words": 4, "protected_kept": 0,
            "lexicon_size": 20, "margin": 0.25, "max_cost": 1.2}
        plan = arabic_spelling.arabic_spell_plan(bundle(
            film={"name": ""},
            source={"text": "", "lexicon_size": 0},
            measured=measured))
        self.assertEqual(plan["errors"], 8)
        self.assertFalse(plan["arabic_spell_ready"])
        for code in ("arabic-spell-film-undeclared",
                     "arabic-spell-source-undeclared",
                     "arabic-spell-cost-over-budget",
                     "arabic-spell-margin-too-thin",
                     "arabic-spell-protected-changed",
                     "arabic-spell-budget-blown",
                     "arabic-spell-unlisted-change",
                     "arabic-spell-output-failed"):
            self.assertIn(code, codes(plan))

    def test_uncertain_warning_pulls_readiness(self):
        text = TEXT + " زقزقة"
        plan = arabic_spelling.arabic_spell_plan(bundle(
            source={"text": text,
                    "lexicon_size": len(LEXICON)},
            measured=arabic_spelling.arabic_spell_fix(
                text, LEXICON, protected=["كده"])))
        self.assertEqual(plan["errors"], 0)
        self.assertEqual(plan["warnings"], 1)
        self.assertIn("arabic-spell-uncertain-words", codes(plan))
        self.assertFalse(plan["arabic_spell_ready"])
        self.assertFalse(plan["arabic_spell_verified"])

    def test_source_mismatch(self):
        plan = arabic_spelling.arabic_spell_plan(bundle(
            source={"text": "نص آخر تماما",
                    "lexicon_size": len(LEXICON)}))
        self.assertIn("arabic-spell-source-mismatch", codes(plan))

    def test_budget_high_warning(self):
        text = "صدرى " + " ".join(LEXICON[:7])
        plan = arabic_spelling.arabic_spell_plan(bundle(
            source={"text": text,
                    "lexicon_size": len(LEXICON)},
            measured=arabic_spelling.arabic_spell_fix(
                text, LEXICON)))
        self.assertIn("arabic-spell-budget-high", codes(plan))
        self.assertEqual(plan["errors"], 0)

    def test_no_output_and_unknown_status(self):
        plan = arabic_spelling.arabic_spell_plan(bundle(
            measured={"status": "running", "original": TEXT,
                      "corrected": "", "changes": [],
                      "uncertain": [], "words": 0}))
        self.assertIn("arabic-spell-no-output", codes(plan))
        self.assertIn("arabic-spell-status-unknown", codes(plan))
        self.assertFalse(plan["complete"])

    def test_accepted_waiver_needs_code_and_reason(self):
        text = TEXT + " زقزقة"
        base = bundle(
            source={"text": text,
                    "lexicon_size": len(LEXICON)},
            measured=arabic_spelling.arabic_spell_fix(
                text, LEXICON, protected=["كده"]))
        waived = arabic_spelling.arabic_spell_plan(dict(
            base, accepted=[{
                "code": "arabic-spell-uncertain-words",
                "reason": "المالك أكد الكلمة"}]))
        self.assertEqual(waived["findings"], [])
        self.assertEqual(waived["waived"],
                         ["arabic-spell-uncertain-words"])
        # التحذير يسحب التحقق حتى بعد الإعفاء:
        self.assertFalse(waived["arabic_spell_ready"])
        bad = arabic_spelling.arabic_spell_plan(dict(
            base, accepted=[{"code": "arabic-spell-nope",
                             "reason": "x"},
                            {"code":
                             "arabic-spell-uncertain-words"}]))
        self.assertIn("arabic-spell-accept-unknown-code",
                      codes(bad))
        self.assertIn("arabic-spell-accept-no-reason", codes(bad))

    def test_check_rejects_foreign_plan(self):
        with self.assertRaises(ValueError):
            arabic_spelling.arabic_spell_check({"kind": "x"})
        with self.assertRaises(ValueError):
            arabic_spelling.arabic_spell_plan("not-a-dict")

    def test_report_and_text_and_coverage(self):
        plan = arabic_spelling.arabic_spell_plan(bundle())
        report = arabic_spelling.arabic_spell_report(plan)
        self.assertEqual(report["by_code"], {})
        self.assertIn("SHIPS", report["text"])
        cov = arabic_spelling.arabic_spell_coverage()
        self.assertEqual(cov["total"], 6)
        self.assertEqual(cov["enforced"], 6)
        self.assertEqual(
            cov["guarantees"],
            ["declared", "margin", "protected", "budget",
             "faithful", "output"])
        lex = [p for p in cov["pipeline"]
               if p["stage"] == "lexicon"][0]
        self.assertEqual(lex["status"], "new")


class HandlerTests(unittest.TestCase):
    def test_handler_fix_mode(self):
        out = core.execute("film.arabic_spell", {
            "film": {"name": "dua-reel-v3"},
            "text": TEXT, "lexicon": LEXICON,
            "protected": ["كده"]})
        result = out["result"]
        self.assertEqual(result["mode"], "fix")
        self.assertTrue(result["arabic_spell_ready"])
        self.assertIn("صدري", result["corrected"])
        self.assertEqual(len(result["changes"]), 2)

    def test_handler_declared_mode(self):
        out = core.execute("film.arabic_spell", bundle())
        self.assertEqual(out["result"]["mode"], "declared")
        self.assertTrue(out["result"]["arabic_spell_ready"])

    def test_handler_requires_text_and_lexicon(self):
        with self.assertRaises(ValueError):
            core.execute("film.arabic_spell",
                         {"film": {"name": "x"}})

    def test_registered_and_planned(self):
        self.assertIn("film.arabic_spell", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 299)
        plan = core.plan("تصحيح إملاء عربي للنص")
        self.assertIn("film.arabic_spell",
                      [s["id"] for s in plan["steps"]])


if __name__ == "__main__":
    unittest.main()
