"""اختبارات بوابة cueseg (film.cueseg).

الحالة الجيدة والتحذيرية والسيئة بأرقام مرجع القلم
حرفيًا (دلتا 978196f حتى 90d1663): الجيدة إشارتان/
13 كلمة/تكلفة 2.242444 وهاش 28df615d، التحذيرية
تكلفة 3.665701 وهاش 795da8d8 وتحذير سرعة واحد،
والسيئة كلمة 33 حرفًا و7 أخطاء + تحذيران.
"""

import copy
import hashlib
import json
import unittest

from white_rose import core, cueseg
from white_rose.cueseg import cue_segment

GOOD_WORDS = [
    ("اللهم", 0.0, 0.45), ("اشرح", 0.5, 0.9),
    ("لي", 0.95, 1.15), ("صدري،", 1.2, 1.65),
    ("ويسر", 1.75, 2.15), ("لي", 2.2, 2.4),
    ("أمري.", 2.45, 2.9), ("واحلل", 3.4, 3.85),
    ("عقدة", 3.9, 4.3), ("من", 4.35, 4.55),
    ("لساني،", 4.6, 5.05), ("يفقهوا", 5.15, 5.65),
    ("قولي.", 5.7, 6.15),
]
WARN_WORDS = [
    (w, round(s * 0.7, 6), round(e * 0.7, 6))
    for w, s, e in GOOD_WORDS]
BAD_WORDS = [
    ("كلمةطويلةجداجداجداجداجداجداجداجدا", 0.0, 0.5),
    ("قصيرة.", 0.6, 1.0),
]
PEN_GOOD_SHA = ("28df615d6d5010aa6050da985cf13b2dda7964339"
                "ecad2aadd0d741f0549f7ab")
PEN_WARN_SHA = ("795da8d8cef3de2509f4ea44aeafa7e45f7be4158"
                "32973599fa75a7ebebb0088")


def bundle(words=GOOD_WORDS, measured=None, film=None,
           source=None, params=None, status=None):
    if measured is None:
        measured = cue_segment(words, params)
    return {"film": ({"name": "dua-reel-v3"}
                     if film is None else film),
            "source": ("aligned words v2" if source is None
                       else source),
            "words": words, "params": params,
            "measured": measured,
            "status": status or measured.get("status"),
            "accepted": []}


def codes(result):
    return {f["code"] for f in result["findings"]}


class SegmentTests(unittest.TestCase):
    def test_good_matches_pen_reference(self):
        m = cue_segment(GOOD_WORDS)
        self.assertEqual(m["cue_count"], 2)
        self.assertEqual(m["word_count"], 13)
        self.assertEqual(m["total_cost"], 2.242444)
        self.assertEqual(m["max_cps"], 12.0)
        self.assertEqual(m["max_lines_used"], 2)
        self.assertEqual(m["sentence_breaks"], 1)
        self.assertEqual(m["sha256"], PEN_GOOD_SHA)

    def test_good_cues_exact(self):
        cues = cue_segment(GOOD_WORDS)["cues"]
        self.assertEqual(cues[0]["lines"],
                         ["اللهم اشرح لي",
                          "صدري، ويسر لي أمري."])
        self.assertEqual(cues[0]["break_after"], "sentence")
        self.assertEqual(cues[0]["cost"], 0.334944)
        self.assertEqual(cues[1]["start_s"], 3.4)
        self.assertEqual(cues[1]["break_after"], "end")
        self.assertEqual(cues[1]["cost"], 1.9075)

    def test_warn_matches_pen_reference(self):
        m = cue_segment(WARN_WORDS)
        self.assertEqual(m["total_cost"], 3.665701)
        self.assertEqual(m["max_cps"], 17.142857)
        self.assertEqual(m["sha256"], PEN_WARN_SHA)

    def test_words_tile_verbatim(self):
        m = cue_segment(GOOD_WORDS)
        flat = [w["word"] for c in m["cues"]
                for w in c["words"]]
        self.assertEqual(flat, [w for w, _, _ in GOOD_WORDS])

    def test_dict_word_forms(self):
        words = [{"text": w, "start": s, "end": e}
                 for w, s, e in GOOD_WORDS]
        self.assertEqual(cue_segment(words)["sha256"],
                         PEN_GOOD_SHA)

    def test_params_override(self):
        m = cue_segment(GOOD_WORDS, {"max_chars": 40})
        self.assertEqual(m["params"]["max_chars"], 40)
        self.assertTrue(all(
            len(line) <= 40
            for c in m["cues"] for line in c["lines"]))

    def test_unknown_param_rejected(self):
        with self.assertRaises(ValueError):
            cue_segment(GOOD_WORDS, {"bogus": 1})

    def test_param_out_of_range_rejected(self):
        with self.assertRaises(ValueError):
            cue_segment(GOOD_WORDS, {"max_chars": 4})
        with self.assertRaises(ValueError):
            cue_segment(GOOD_WORDS, {"max_lines": 9})

    def test_empty_words_rejected(self):
        with self.assertRaises(ValueError):
            cue_segment([])

    def test_unordered_words_rejected(self):
        with self.assertRaises(ValueError):
            cue_segment([("أ", 1.0, 1.2), ("ب", 0.5, 0.7)])

    def test_bad_word_timing_rejected(self):
        with self.assertRaises(ValueError):
            cue_segment([("أ", 1.0, 0.5)])

    def test_force_gap_breaks(self):
        words = [("أولى", 0.0, 0.4), ("ثانية", 0.5, 0.9),
                 ("ثالثة", 2.5, 2.9), ("رابعة.", 3.0, 3.4)]
        m = cue_segment(words)
        self.assertEqual(m["cues"][0]["break_after"], "gap")
        self.assertEqual(m["cue_count"], 2)

    def test_overflow_word_flagged_not_split(self):
        m = cue_segment(BAD_WORDS)
        self.assertEqual(m["overflow_cues"], 1)
        self.assertEqual(m["total_cost"], 37.076834)
        self.assertTrue(m["cues"][0]["overflow"])
        self.assertEqual(len(m["cues"][0]["lines"]), 1)

    def test_min_duration_extension_capped_by_gap(self):
        cues = cue_segment(BAD_WORDS)["cues"]
        self.assertEqual(cues[0]["end_s"], 0.52)
        self.assertEqual(cues[1]["duration_s"], 1.0)
        self.assertEqual(cues[1]["end_s"], 1.6)


class GateTests(unittest.TestCase):
    def test_good_bundle_ready(self):
        r = cueseg.cueseg_report(
            cueseg.cueseg_plan(bundle()))
        self.assertEqual(r["errors"], 0)
        self.assertEqual(r["warnings"], 0)
        self.assertTrue(r["cueseg_ready"])
        self.assertTrue(r["cueseg_verified"])
        self.assertEqual(r["facts"]["sha256"], PEN_GOOD_SHA)

    def test_warn_bundle_one_warning_not_ready(self):
        r = cueseg.cueseg_report(cueseg.cueseg_plan(
            bundle(words=WARN_WORDS)))
        self.assertEqual(r["errors"], 0)
        self.assertEqual(r["warnings"], 1)
        self.assertEqual(codes(r), {"cueseg-reading-fast"})
        self.assertFalse(r["cueseg_ready"])
        self.assertTrue(r["ok"])

    def test_bad_bundle_matches_pen_reference(self):
        measured = cue_segment(BAD_WORDS)
        measured["status"] = "failed"
        measured["cues"][0]["text"] = "مزيفة"
        measured["sha256"] = "0" * 64
        r = cueseg.cueseg_report(cueseg.cueseg_plan(
            bundle(words=BAD_WORDS, measured=measured,
                   film={}, source="", status="failed")))
        self.assertEqual(r["errors"], 7)
        self.assertEqual(r["warnings"], 2)
        self.assertEqual(codes(r), {
            "cueseg-film-undeclared",
            "cueseg-source-undeclared",
            "cueseg-measured-mismatch",
            "cueseg-line-overflow",
            "cueseg-reading-too-fast",
            "cueseg-duration-short",
            "cueseg-orphan-cues",
            "cueseg-sha-mismatch",
            "cueseg-output-failed"})
        self.assertEqual(r["facts"]["total_cost"], 37.076834)
        self.assertEqual(r["facts"]["max_cps"], 63.461538)

    def test_undeclared_words(self):
        b = bundle()
        b["words"] = None
        r = cueseg.cueseg_report(cueseg.cueseg_plan(b))
        self.assertIn("cueseg-words-undeclared", codes(r))
        self.assertFalse(r["complete"])

    def test_tampered_cues_mismatch(self):
        measured = cue_segment(GOOD_WORDS)
        measured["cues"] = copy.deepcopy(measured["cues"])
        measured["cues"][0]["text"] = "مبدلة"
        r = cueseg.cueseg_report(cueseg.cueseg_plan(
            bundle(measured=measured)))
        self.assertIn("cueseg-measured-mismatch", codes(r))

    def test_status_unknown(self):
        r = cueseg.cueseg_report(cueseg.cueseg_plan(
            bundle(status="running")))
        self.assertIn("cueseg-status-unknown", codes(r))

    def test_accepted_warning_waived_but_not_verified(self):
        b = bundle(words=WARN_WORDS)
        b["accepted"] = [{
            "code": "cueseg-reading-fast",
            "reason": "dense dua, accepted by owner"}]
        r = cueseg.cueseg_report(cueseg.cueseg_plan(b))
        self.assertEqual(r["warnings"], 0)
        self.assertEqual(r["waived"],
                         ["cueseg-reading-fast"])
        self.assertFalse(r["cueseg_ready"])

    def test_accept_without_reason_rejected(self):
        b = bundle(words=WARN_WORDS)
        b["accepted"] = [{"code": "cueseg-reading-fast"}]
        r = cueseg.cueseg_report(cueseg.cueseg_plan(b))
        self.assertIn("cueseg-accept-no-reason", codes(r))

    def test_accept_unknown_code_rejected(self):
        b = bundle()
        b["accepted"] = [{"code": "cueseg-bogus",
                          "reason": "why not"}]
        r = cueseg.cueseg_report(cueseg.cueseg_plan(b))
        self.assertIn("cueseg-accept-unknown-code", codes(r))

    def test_check_rejects_foreign_plan(self):
        with self.assertRaises(ValueError):
            cueseg.cueseg_check({"kind": "notation"})

    def test_coverage_six_guarantees(self):
        cov = cueseg.cueseg_coverage()
        self.assertEqual(cov["total"], 6)
        self.assertEqual(cov["enforced"], 6)
        self.assertEqual(cov["guarantees"], [
            "declared", "segmented", "readable",
            "timing", "verbatim", "output"])


class RegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.cueseg", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 282)

    def test_handler_segment_mode(self):
        r = core.HANDLERS["film.cueseg"]({
            "film": {"name": "dua-reel-v3"},
            "source": "aligned words v2",
            "words": GOOD_WORDS})
        self.assertEqual(r["mode"], "segment")
        self.assertTrue(r["cueseg_ready"])
        self.assertEqual(r["measured"]["sha256"],
                         PEN_GOOD_SHA)

    def test_plan_routing(self):
        plan = core.plan(
            "تقطيع إشارات ترجمة مقروءة cueseg")
        ids = [s["id"] for s in plan["steps"]]
        self.assertIn("film.cueseg", ids)

    def test_demo_json_hash(self):
        with open("examples/cueseg_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 166)
        self.assertTrue(demo["cueseg_success"]
                        ["cueseg_ready"])
        self.assertEqual(
            demo["cueseg_success"]["facts"]["sha256"],
            PEN_GOOD_SHA)
        self.assertEqual(demo["cueseg_warnings"]
                         ["warnings"], 1)
        self.assertEqual(demo["cueseg_failure"]["errors"], 7)
        self.assertEqual(demo["cueseg_failure"]
                         ["warnings"], 2)
        self.assertEqual(demo["sample_segmentation"]
                         ["sha256"], PEN_GOOD_SHA)
        body = {k: v for k, v in demo.items() if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, sort_keys=True, separators=(",", ":"),
            ensure_ascii=False).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)


if __name__ == "__main__":
    unittest.main()
