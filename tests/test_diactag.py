"""اختبارات بوابة diactag (film.diactag).

الحالة الجيدة والتحذيرية والسيئة بأرقام مرجع القلم
حرفيًا (دلتا 90d1663 حتى 90189f7): الجيدة 7 كلمات/
5 مطبقة/1 يد/1 ممتنعة وهاش 6135cece، التحذيرية عتبة
0.80 وامتناع 2/7 وهاش f67093a8 وتحذيران، والسيئة
9 أخطاء بنفس الأكواد والرسائل والحقائق.
"""

import copy
import hashlib
import json
import unittest

from white_rose import core, diactag
from white_rose.diactag import tashkeel_gate_apply

TEXT = "اللَّهُمَّ اشرح لي صدري ويسر لي أمري"
GOOD_PROPS = [
    ("اللَّهُمَ", 0.99), ("اِشْرَحْ", 0.96),
    ("لِي", 0.98), ("صَدْرِي", 0.93),
    ("وَيَسِّرْ", 0.91), ("لِي", 0.97),
    ("أَمْرِي", 0.62),
]
WARN_PROPS = GOOD_PROPS[:4] + [("وَيَسِّرْ", 0.78)] \
    + GOOD_PROPS[5:]
BAD_TEXT = "اشرح لي صدري أمري"
BAD_PROPS = [
    ("اِشْرَحْ", 0.96), ("لِيَ", 0.4),
    ("قلبي", 0.99), ("أَمْرِيَْ", 0.95),
]
PEN_GOOD_SHA = ("6135cecea4bc036685377c9005ab83f7f49b356ad"
                "504b1c09b95f250fe464d97")
PEN_WARN_SHA = ("f67093a87b3f9901995cc4fc51334c2d14a99de"
                "063b00c116a39dee2c89f4012")


def bundle(text=TEXT, proposals=GOOD_PROPS, measured=None,
           film=None, source=None, threshold=0.85,
           status=None):
    if measured is None:
        measured = tashkeel_gate_apply(
            text, proposals, threshold)
    return {"film": ({"name": "dua-reel-v3"}
                     if film is None else film),
            "source": ("diactag-2.0" if source is None
                       else source),
            "text": text, "proposals": proposals,
            "threshold": threshold,
            "measured": measured,
            "status": status or measured.get("status"),
            "accepted": []}


def bad_bundle():
    measured = {
        "status": "failed", "threshold": 0.5,
        "input_text": BAD_TEXT, "output_text": "مزيف",
        "word_count": 4,
        "decisions": [
            {"index": 0, "word": "اشرح",
             "proposal": "اِشْرَحْ", "confidence": 0.96,
             "decision": "applied", "output": "اِشْرَحْ",
             "ignored": False, "marks_added": 4},
            {"index": 1, "word": "لي",
             "proposal": "لِيَ", "confidence": 0.4,
             "decision": "applied", "output": "لي",
             "ignored": False, "marks_added": 0},
            {"index": 2, "word": "صدري",
             "proposal": "قلبي", "confidence": 0.99,
             "decision": "rejected-mismatch",
             "output": "صدري", "ignored": False,
             "marks_added": 0},
            {"index": 3, "word": "أمري",
             "proposal": "أَمْرِيَْ", "confidence": 0.95,
             "decision": "rejected-invalid",
             "output": "أمري", "ignored": False,
             "marks_added": 0},
        ],
        "applied_count": 1, "hand_count": 0,
        "abstained_count": 1, "rejected_count": 2,
        "review_words": ["لي"], "abstain_share": 0.25,
        "mean_applied_confidence": 0.96,
        "min_applied_confidence": 0.96,
        "sha256": "0" * 64}
    return bundle(text=BAD_TEXT, proposals=BAD_PROPS,
                  measured=measured, film={}, source="",
                  threshold=0.5, status="failed")


def codes(result):
    return {f["code"] for f in result["findings"]}


class ApplyTests(unittest.TestCase):
    def test_good_matches_pen_reference(self):
        m = tashkeel_gate_apply(TEXT, GOOD_PROPS)
        self.assertEqual(m["word_count"], 7)
        self.assertEqual(m["applied_count"], 5)
        self.assertEqual(m["hand_count"], 1)
        self.assertEqual(m["abstained_count"], 1)
        self.assertEqual(m["rejected_count"], 0)
        self.assertEqual(m["abstain_share"], 0.142857)
        self.assertEqual(m["mean_applied_confidence"], 0.95)
        self.assertEqual(m["min_applied_confidence"], 0.91)
        self.assertEqual(m["sha256"], PEN_GOOD_SHA)

    def test_good_output_and_decisions_exact(self):
        m = tashkeel_gate_apply(TEXT, GOOD_PROPS)
        self.assertEqual(
            m["output_text"],
            "اللَّهُمَّ اِشْرَحْ لِي صَدْرِي وَيَسِّرْ لِي أمري")
        self.assertEqual(
            [d["decision"] for d in m["decisions"]],
            ["hand"] + ["applied"] * 5 + ["abstained"])
        self.assertTrue(m["decisions"][0]["ignored"])
        self.assertEqual(m["decisions"][0]["output"],
                         "اللَّهُمَّ")
        self.assertEqual(m["review_words"], ["أمري"])
        self.assertEqual(m["decisions"][4]["marks_added"], 5)

    def test_warn_matches_pen_reference(self):
        m = tashkeel_gate_apply(TEXT, WARN_PROPS, 0.8)
        self.assertEqual(m["applied_count"], 4)
        self.assertEqual(m["abstained_count"], 2)
        self.assertEqual(m["abstain_share"], 0.285714)
        self.assertEqual(m["mean_applied_confidence"], 0.96)
        self.assertEqual(m["review_words"], ["ويسر", "أمري"])
        self.assertEqual(m["sha256"], PEN_WARN_SHA)

    def test_bad_derived_facts(self):
        m = tashkeel_gate_apply(BAD_TEXT, BAD_PROPS, 0.5)
        self.assertEqual(
            (m["applied_count"], m["abstained_count"],
             m["rejected_count"]), (1, 1, 2))
        self.assertEqual(m["abstain_share"], 0.25)
        self.assertEqual(
            [d["decision"] for d in m["decisions"]],
            ["applied", "abstained", "rejected-mismatch",
             "rejected-invalid"])

    def test_separators_preserved(self):
        m = tashkeel_gate_apply(
            "اشرح  لي\nصدري",
            [("اِشْرَحْ", 0.9), ("لِي", 0.9),
             ("صَدْرِي", 0.9)])
        self.assertEqual(m["output_text"],
                         "اِشْرَحْ  لِي\nصَدْرِي")

    def test_dict_proposals_and_threshold_edge(self):
        m = tashkeel_gate_apply(
            "اشرح", [{"vocalised": "اِشْرَحْ",
                       "confidence": 0.85}])
        self.assertEqual(m["decisions"][0]["decision"],
                         "applied")

    def test_hand_word_never_overwritten(self):
        m = tashkeel_gate_apply(
            "اللَّهُمَّ", [("اللَّهُمَ", 1.0)])
        self.assertEqual(m["output_text"], "اللَّهُمَّ")
        self.assertEqual(m["hand_count"], 1)

    def test_invalid_inputs_raise(self):
        for text, props, thr in (
                ("", [], 0.85),
                ("اشرح لي", [("اِشْرَحْ", 0.9)], 0.85),
                ("اشرح", [("اِشْرَحْ", 1.2)], 0.85),
                ("اشرح", [("", 0.9)], 0.85),
                ("اشرح", [("اِشْرَحْ", 0.9)], 0.0),
                ("اشرح", [("اِشْرَحْ", 0.9)], 1.5)):
            with self.assertRaises(ValueError):
                tashkeel_gate_apply(text, props, thr)


class GateTests(unittest.TestCase):
    def test_good_gate_ships(self):
        r = diactag.diactag_report(
            diactag.diactag_plan(bundle()))
        self.assertTrue(r["ok"] and r["diactag_ready"]
                        and r["diactag_verified"]
                        and r["complete"])
        self.assertEqual((r["errors"], r["warnings"]), (0, 0))
        self.assertEqual(r["facts"]["sha256"], PEN_GOOD_SHA)
        self.assertEqual(
            r["text"],
            "diactag: 0 error(s), 0 warning(s), "
            "diactag_ready=True — SHIPS")

    def test_warn_gate_two_warnings(self):
        r = diactag.diactag_report(diactag.diactag_plan(
            bundle(proposals=WARN_PROPS, threshold=0.8)))
        self.assertTrue(r["ok"])
        self.assertFalse(r["diactag_ready"])
        self.assertEqual(
            [f["code"] for f in r["findings"]],
            ["diactag-threshold-loose",
             "diactag-many-abstained"])
        self.assertEqual(r["facts"]["sha256"], PEN_WARN_SHA)

    def test_bad_gate_nine_errors_exact(self):
        r = diactag.diactag_report(
            diactag.diactag_plan(bad_bundle()))
        self.assertEqual((r["errors"], r["warnings"]), (9, 0))
        self.assertFalse(r["ok"] or r["complete"]
                         or r["diactag_ready"])
        self.assertEqual(
            [f["code"] for f in r["findings"]],
            ["diactag-film-undeclared",
             "diactag-source-undeclared",
             "diactag-threshold-low",
             "diactag-measured-mismatch",
             "diactag-applied-below-threshold",
             "diactag-letter-rewrite",
             "diactag-invalid-marks",
             "diactag-sha-mismatch",
             "diactag-output-failed"])
        self.assertEqual(r["facts"]["word_count"], 4)
        self.assertEqual(r["facts"]["abstain_share"], 0.25)

    def test_undeclared_text_and_proposals(self):
        b = bundle()
        b["text"] = ""
        b["proposals"] = []
        r = diactag.diactag_check(diactag.diactag_plan(b))
        self.assertIn("diactag-text-undeclared", codes(r))
        self.assertIn("diactag-proposals-undeclared",
                      codes(r))

    def test_invalid_input_alignment(self):
        b = bundle(proposals=GOOD_PROPS[:3],
                   measured=tashkeel_gate_apply(
                       TEXT, GOOD_PROPS))
        r = diactag.diactag_check(diactag.diactag_plan(b))
        self.assertIn("diactag-invalid-input", codes(r))

    def test_threshold_floor_and_default(self):
        b = bundle(threshold=0.69)
        r = diactag.diactag_check(diactag.diactag_plan(b))
        self.assertIn("diactag-threshold-low", codes(r))
        b = bundle()
        del b["threshold"]
        r = diactag.diactag_check(diactag.diactag_plan(b))
        self.assertEqual(r["errors"], 0)

    def test_mostly_abstained_is_error(self):
        props = [(v, 0.1) for v, _ in GOOD_PROPS]
        r = diactag.diactag_check(diactag.diactag_plan(
            bundle(proposals=props)))
        self.assertIn("diactag-mostly-abstained", codes(r))

    def test_hand_overwritten_detected(self):
        m = tashkeel_gate_apply(TEXT, GOOD_PROPS)
        m = copy.deepcopy(m)
        m["decisions"][0]["output"] = "اللَّهُمَ"
        r = diactag.diactag_check(diactag.diactag_plan(
            bundle(measured=m)))
        self.assertIn("diactag-hand-overwritten", codes(r))
        self.assertIn("diactag-measured-mismatch", codes(r))

    def test_status_unknown(self):
        b = bundle(status="running")
        r = diactag.diactag_check(diactag.diactag_plan(b))
        self.assertIn("diactag-status-unknown", codes(r))

    def test_accepted_waiver_rules(self):
        b = bundle(proposals=WARN_PROPS, threshold=0.8)
        b["accepted"] = [
            {"code": "diactag-threshold-loose",
             "reason": "checked by hand"},
            {"code": "diactag-many-abstained", "reason": ""},
            {"code": "diactag-nope", "reason": "x"}]
        r = diactag.diactag_check(diactag.diactag_plan(b))
        self.assertEqual(r["waived"],
                         ["diactag-threshold-loose"])
        self.assertIn("diactag-accept-no-reason", codes(r))
        self.assertIn("diactag-accept-unknown-code", codes(r))
        self.assertFalse(r["diactag_ready"])

    def test_check_rejects_non_plan(self):
        with self.assertRaises(ValueError):
            diactag.diactag_check({"kind": "other"})
        with self.assertRaises(ValueError):
            diactag.diactag_plan("nope")

    def test_coverage_six_guarantees(self):
        c = diactag.diactag_coverage()
        self.assertEqual((c["total"], c["enforced"]), (6, 6))
        self.assertEqual(
            c["guarantees"],
            ["declared", "gated", "hand", "letters",
             "abstain", "output"])


class HandlerTests(unittest.TestCase):
    def test_registered_in_core(self):
        self.assertIn("film.diactag", core.HANDLERS)
        self.assertIn("film.diactag", core.INFO)
        self.assertEqual(len(core.HANDLERS), 217)

    def test_handler_apply_mode(self):
        r = core.HANDLERS["film.diactag"]({
            "film": {"name": "dua-reel-v3"},
            "source": "diactag-2.0", "text": TEXT,
            "proposals": GOOD_PROPS})
        self.assertEqual(r["mode"], "apply")
        self.assertTrue(r["diactag_ready"])
        self.assertEqual(r["measured"]["sha256"],
                         PEN_GOOD_SHA)

    def test_handler_declared_mode(self):
        r = core.HANDLERS["film.diactag"](bundle())
        self.assertEqual(r["mode"], "declared")
        self.assertNotIn("measured", r)

    def test_handler_needs_input(self):
        with self.assertRaises(ValueError):
            core.HANDLERS["film.diactag"]({"film": {}})

    def test_demo_file_hash(self):
        with open("examples/diactag_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 167)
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
