"""اختبارات بوابة foldkey (film.foldkey).

الحالة الجيدة والتحذيرية والسيئة بأرقام مرجع القلم
حرفيًا (دلتا foldkey بين 50a4f67 و7c9cc3a): الجيدة
8 عناصر/6 فريدة/تكراران/حصة 0.25 وهاش 545b9b60،
التحذيرية 7/5/2 وحصة 0.285714 وزوج قريب جاكارد
0.857143 وهاش 606af92c وتحذيران، والسيئة 7 أخطاء
بنفس الأكواد والرسائل والحقائق.
"""

import copy
import hashlib
import json
import unittest

from white_rose import core, foldkey
from white_rose.foldkey import (arabic_dedupe_index,
                                arabic_fold_key)

GOOD_ITEMS = [
    {"id": "dua-001",
     "text": "اللَّهُمَّ اشْرَحْ لِي صَدْرِي وَيَسِّرْ لِي أَمْرِي"},
    {"id": "dua-002",
     "text": "اللهم اشرح لي صدري ويسر لي امري"},
    {"id": "dua-003",
     "text": "يا رب ارزقني راحة البال وطمأنينة القلب"},
    {"id": "dua-004",
     "text": "يا رب ارزقنى راحه البال وطمأنينه القلب!"},
    {"id": "dua-005",
     "text": "اللهم اغفر لي ولوالدي وللمؤمنين يوم يقوم الحساب"},
    {"id": "dua-006",
     "text": "سبحان الله وبحمده سبحان الله العظيم"},
    {"id": "dua-007",
     "text": "حسبي الله لا إله إلا هو عليه توكلت"},
    {"id": "dua-008",
     "text": "اللهم إني أسألك العفو والعافية في الدنيا والآخرة"},
]
WARN_ITEMS = GOOD_ITEMS[:6] + [
    {"id": "dua-009",
     "text": "اللهم اشرح لي صدري ويسر لي امري دائما"}]
PEN_GOOD_SHA = ("545b9b60f7027069bd8fdab00fa96c5f563def20"
                "b539a2f289d8565af48ec958")
PEN_WARN_SHA = ("606af92c6717f40ed210de5ab08ed0431cc8aa4d"
                "7650e8c8c5e9cc6283b9f831")


def bundle(items=None, measured=None, film=None,
           source=None, threshold=None, status=None):
    items = GOOD_ITEMS if items is None else items
    if measured is None:
        measured = arabic_dedupe_index(
            items, 0.90 if threshold is None else threshold)
    b = {"film": ({"name": "dua-corpus"}
                  if film is None else film),
         "source": ("collection 2026-12-10"
                    if source is None else source),
         "items": items,
         "measured": measured,
         "status": status or measured.get("status"),
         "accepted": []}
    if threshold is not None:
        b["near_threshold"] = threshold
    return b


def bad_bundle():
    measured = copy.deepcopy(arabic_dedupe_index(
        GOOD_ITEMS, 0.60))
    measured["entries"][0]["display"] = "edited"
    measured["groups"] = []
    measured["sha256"] = "0" * 64
    measured["status"] = "failed"
    return bundle(measured=measured, film={"name": ""},
                  source="", threshold=0.60)


def codes(result):
    return [f["code"] for f in result["findings"]]


class KeyTests(unittest.TestCase):
    def test_vocalised_twin_same_key(self):
        self.assertEqual(
            arabic_fold_key(GOOD_ITEMS[0]["text"]),
            arabic_fold_key(GOOD_ITEMS[1]["text"]))

    def test_taa_maqsura_punctuation_twin(self):
        self.assertEqual(
            arabic_fold_key(GOOD_ITEMS[2]["text"]),
            "يا رب ارزقني راحه البال وطمانينه القلب")
        self.assertEqual(
            arabic_fold_key(GOOD_ITEMS[3]["text"]),
            arabic_fold_key(GOOD_ITEMS[2]["text"]))

    def test_latin_lowered_and_space_collapsed(self):
        self.assertEqual(
            arabic_fold_key("  Dua   ALLAH,  Akbar! "),
            "dua allah akbar")

    def test_tatweel_and_digits_fold(self):
        self.assertEqual(
            arabic_fold_key("اللهـــم ١٢٣"),
            arabic_fold_key("اللهم 123"))


class IndexTests(unittest.TestCase):
    def test_good_matches_pen_reference(self):
        m = arabic_dedupe_index(GOOD_ITEMS)
        self.assertEqual(m["item_count"], 8)
        self.assertEqual(m["unique_count"], 6)
        self.assertEqual(m["duplicate_count"], 2)
        self.assertEqual(m["duplicate_share"], 0.25)
        self.assertEqual(m["multi_group_count"], 2)
        self.assertEqual(m["largest_group"], 2)
        self.assertEqual(m["near_pair_count"], 0)
        self.assertEqual(m["sha256"], PEN_GOOD_SHA)

    def test_warn_matches_pen_reference(self):
        m = arabic_dedupe_index(WARN_ITEMS, 0.75)
        self.assertEqual(m["item_count"], 7)
        self.assertEqual(m["unique_count"], 5)
        self.assertEqual(m["duplicate_share"], 0.285714)
        self.assertEqual(m["near_pairs"], [{
            "a": "dua-001", "b": "dua-009",
            "jaccard": 0.857143}])
        self.assertEqual(m["sha256"], PEN_WARN_SHA)

    def test_first_occurrence_represents(self):
        m = arabic_dedupe_index(GOOD_ITEMS)
        dup = m["entries"][1]
        self.assertTrue(dup["is_duplicate"])
        self.assertEqual(dup["representative_id"], "dua-001")
        self.assertEqual(
            m["groups"][0]["member_ids"],
            ["dua-001", "dua-002"])

    def test_display_byte_identical(self):
        m = arabic_dedupe_index(GOOD_ITEMS)
        self.assertEqual(
            [e["display"] for e in m["entries"]],
            [i["text"] for i in GOOD_ITEMS])

    def test_near_never_auto_merged(self):
        m = arabic_dedupe_index(WARN_ITEMS, 0.75)
        self.assertEqual(m["unique_count"], 5)
        self.assertIn("dua-009",
                      [g["representative_id"]
                       for g in m["groups"]])

    def test_threshold_gates_near_pairs(self):
        m = arabic_dedupe_index(WARN_ITEMS, 0.90)
        self.assertEqual(m["near_pairs"], [])

    def test_tuple_items_accepted(self):
        m = arabic_dedupe_index(
            [("a", "اللهم اغفر لي"), ("b", "سبحان الله")])
        self.assertEqual(m["unique_count"], 2)

    def test_invalid_items_rejected(self):
        for bad in ([], [{"id": "a", "text": ""}],
                    [{"id": "", "text": "نص"}],
                    [{"id": "a", "text": "نص"},
                     {"id": "a", "text": "آخر"}],
                    [{"id": "a", "text": "!!!"}]):
            with self.assertRaises(ValueError):
                arabic_dedupe_index(bad)

    def test_invalid_threshold_rejected(self):
        for bad in (0, -0.5, 1.5, "loose"):
            with self.assertRaises(ValueError):
                arabic_dedupe_index(GOOD_ITEMS, bad)


class GateTests(unittest.TestCase):
    def test_good_ships(self):
        plan = foldkey.foldkey_plan(bundle())
        self.assertTrue(plan["foldkey_ready"])
        self.assertTrue(plan["foldkey_verified"])
        self.assertEqual(plan["findings"], [])
        self.assertEqual(plan["facts"]["sha256"],
                         PEN_GOOD_SHA)

    def test_warn_two_warnings_not_ready(self):
        plan = foldkey.foldkey_plan(bundle(
            items=WARN_ITEMS, threshold=0.75))
        self.assertEqual(codes(plan), [
            "foldkey-threshold-noticeable",
            "foldkey-near-pairs"])
        self.assertTrue(plan["ok"])
        self.assertFalse(plan["foldkey_ready"])
        self.assertFalse(plan["foldkey_verified"])
        self.assertTrue(plan["complete"])

    def test_bad_seven_errors_pen_codes(self):
        plan = foldkey.foldkey_plan(bad_bundle())
        self.assertEqual(codes(plan), [
            "foldkey-film-undeclared",
            "foldkey-source-undeclared",
            "foldkey-threshold-loose",
            "foldkey-measured-mismatch",
            "foldkey-display-mutated",
            "foldkey-sha-mismatch",
            "foldkey-output-failed"])
        self.assertFalse(plan["ok"])
        self.assertFalse(plan["complete"])
        self.assertEqual(plan["facts"]["item_count"], 8)
        self.assertEqual(plan["facts"]["sha256"], "0" * 64)

    def test_undeclared_items(self):
        plan = foldkey.foldkey_plan(bundle(
            items=[], measured={"status": "completed"}))
        self.assertIn("foldkey-items-undeclared",
                      codes(plan))

    def test_too_few_items(self):
        plan = foldkey.foldkey_plan(
            bundle(items=GOOD_ITEMS[:1]))
        self.assertIn("foldkey-too-few-items", codes(plan))

    def test_many_duplicates_warns(self):
        items = [dict(GOOD_ITEMS[1], id="x-%d" % i)
                 for i in range(3)] + [GOOD_ITEMS[5]]
        plan = foldkey.foldkey_plan(bundle(items=items))
        self.assertIn("foldkey-many-duplicates",
                      codes(plan))

    def test_status_unknown(self):
        plan = foldkey.foldkey_plan(
            bundle(status="running"))
        self.assertIn("foldkey-status-unknown",
                      codes(plan))

    def test_accepted_waives_but_not_verified(self):
        b = bundle(items=WARN_ITEMS, threshold=0.75)
        b["accepted"] = [
            {"code": "foldkey-threshold-noticeable",
             "reason": "reviewed by hand"},
            {"code": "foldkey-near-pairs",
             "reason": "distinct duas confirmed"}]
        plan = foldkey.foldkey_plan(b)
        self.assertEqual(plan["findings"], [])
        self.assertEqual(len(plan["waived"]), 2)
        self.assertFalse(plan["foldkey_ready"])

    def test_accepted_needs_reason_and_known_code(self):
        b = bundle(items=WARN_ITEMS, threshold=0.75)
        b["accepted"] = [
            {"code": "foldkey-near-pairs", "reason": ""},
            {"code": "foldkey-nope", "reason": "x"}]
        found = codes(foldkey.foldkey_plan(b))
        self.assertIn("foldkey-accept-no-reason", found)
        self.assertIn("foldkey-accept-unknown-code", found)

    def test_check_rejects_foreign_plan(self):
        with self.assertRaises(ValueError):
            foldkey.foldkey_check({"kind": "other"})
        with self.assertRaises(ValueError):
            foldkey.foldkey_plan("nope")

    def test_coverage_six_guarantees(self):
        c = foldkey.foldkey_coverage()
        self.assertEqual((c["total"], c["enforced"]), (6, 6))
        self.assertEqual(
            c["guarantees"],
            ["declared", "keys", "duplicates", "near",
             "display", "output"])

    def test_report_and_text(self):
        rep = foldkey.foldkey_report(
            foldkey.foldkey_plan(bundle()))
        self.assertEqual(rep["by_code"], {})
        self.assertIn("SHIPS", rep["text"])
        bad = foldkey.foldkey_report(
            foldkey.foldkey_plan(bad_bundle()))
        self.assertIn("BLOCKED", bad["text"])
        self.assertEqual(
            bad["by_code"]["foldkey-sha-mismatch"], 1)


class HandlerTests(unittest.TestCase):
    def test_registered_in_core(self):
        self.assertIn("film.foldkey", core.HANDLERS)
        self.assertIn("film.foldkey", core.INFO)
        self.assertEqual(len(core.HANDLERS), 267)

    def test_handler_measure_mode(self):
        r = core.HANDLERS["film.foldkey"]({
            "film": {"name": "dua-corpus"},
            "source": "collection 2026-12-10",
            "items": GOOD_ITEMS})
        self.assertEqual(r["mode"], "measure")
        self.assertTrue(r["foldkey_ready"])
        self.assertEqual(r["measured"]["sha256"],
                         PEN_GOOD_SHA)

    def test_handler_declared_mode(self):
        r = core.HANDLERS["film.foldkey"](bundle())
        self.assertEqual(r["mode"], "declared")
        self.assertNotIn("measured", r)
        self.assertTrue(r["foldkey_ready"])

    def test_handler_needs_input(self):
        with self.assertRaises(ValueError):
            core.HANDLERS["film.foldkey"]({"film": {}})

    def test_demo_file_hash(self):
        with open("examples/foldkey_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 170)
        body = {k: v for k, v in demo.items()
                if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
            separators=(",", ":")).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(
            demo["sample_application"]["sha256"],
            PEN_GOOD_SHA)


if __name__ == "__main__":
    unittest.main()
