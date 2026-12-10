"""اختبارات بوابة handtime (film.handtime).

الحالة الجيدة والسيئة والتحذيرية بأرقام مرجع القلم حرفيًا
(دلتا b180079 حتى ae327b6): 7 كلمات، يدوي w0004/w0007،
2 معاد توقيتها، 3 حواف مقصوصة، هاش الدمج f6d6e49e وهاش
اليد f4e1c107، والسيئة 8 أخطاء.
"""

import copy
import hashlib
import json
import unittest

from white_rose import core, handtime
from white_rose.handtime import caption_doc_retime
from white_rose.wordcaps import caption_doc_build

PEN_GOOD_SHA = ("f6d6e49e19ed0fcc1a0f65c2462b0717f70aa022dd"
                "4a2826dd17eb3efcf216db")
PEN_HAND_SHA = ("f4e1c107fa9b05abddc86d0420a757aec68b9778ac"
                "6fcf8be3c5a183faf8336d")


def doc():
    return caption_doc_build([
        ("اللهم", 0.00, 0.45), ("اشرح", 0.50, 0.95),
        ("لي", 1.00, 1.45), ("صدري", 1.50, 1.95),
        ("ويسر", 2.00, 2.45), ("لي", 2.50, 2.95),
        ("أمري", 3.00, 3.45)])


def auto(w0006=(2.45, 3.12)):
    return [
        {"id": "w0001", "word": "اللهم",
         "start_s": 0.02, "end_s": 0.47},
        {"id": "w0002", "word": "اشرح",
         "start_s": 0.52, "end_s": 0.97},
        {"id": "w0003", "word": "لي",
         "start_s": 0.95, "end_s": 1.62},
        {"id": "w0004", "word": "صدري",
         "start_s": 1.35, "end_s": 2.10},
        {"id": "w0005", "word": "ويسر",
         "start_s": 1.85, "end_s": 2.42},
        {"id": "w0006", "word": "لي",
         "start_s": w0006[0], "end_s": w0006[1]},
        {"id": "w0007", "word": "أمري",
         "start_s": 2.85, "end_s": 3.60}]


def bundle(auto_in=None, hand=("w0004", "w0007"),
           measured=None, film=None, label=None):
    source_doc = doc()
    timings = auto() if auto_in is None else auto_in
    if measured is None:
        measured = caption_doc_retime(
            source_doc, timings, hand_ids=hand)
    return {"film": film or {"name": "dua-reel-v3"},
            "source": {
                "timings": ("faster-whisper re-align"
                            if label is None else label),
                "doc": source_doc, "auto_timings": timings,
                "hand_ids": list(hand)},
            "measured": measured, "accepted": []}


def codes(result):
    return {f["code"] for f in result["findings"]}


class RetimeTests(unittest.TestCase):
    def test_keeps_hand_and_trims_auto_edges(self):
        source_doc = doc()
        snapshot = copy.deepcopy(source_doc)
        out = caption_doc_retime(
            source_doc, auto(), hand_ids=("w0004", "w0007"))
        self.assertEqual(source_doc, snapshot)
        words = {w["id"]: w for w in out["doc"]["words"]}
        self.assertEqual(
            (words["w0004"]["word"], words["w0004"]["start_s"],
             words["w0004"]["end_s"]), ("صدري", 1.5, 1.95))
        self.assertEqual(
            (words["w0007"]["start_s"], words["w0007"]["end_s"]),
            (3.0, 3.45))
        self.assertIs(words["w0004"]["hand"], True)
        self.assertIs(words["w0007"]["hand"], True)
        audit = {a["id"]: a for a in out["audit"]}
        self.assertEqual(audit["w0004"]["action"], "kept-hand")
        self.assertIs(audit["w0004"]["auto_ignored"], True)
        self.assertEqual(audit["w0003"]["action"], "trimmed-edge")
        self.assertEqual(audit["w0003"]["after"],
                         {"start_s": 0.97, "end_s": 1.5})
        self.assertEqual(audit["w0003"]["trimmed_s"], 0.14)
        self.assertEqual(audit["w0005"]["after"]["start_s"], 1.95)
        self.assertEqual(audit["w0005"]["trimmed_s"], 0.1)
        self.assertEqual(audit["w0006"]["after"]["end_s"], 3.0)
        self.assertEqual(audit["w0006"]["trimmed_s"], 0.12)
        self.assertEqual(out["retimed_count"], 2)
        self.assertEqual(out["trimmed_count"], 3)
        self.assertEqual(out["kept_hand_count"], 2)
        self.assertEqual(out["unchanged_count"], 0)
        self.assertEqual(out["conflicts"], [])
        self.assertEqual(out["hand_share"], 0.285714)
        self.assertEqual(out["sha256"], PEN_GOOD_SHA)
        self.assertEqual(out["hand_sha256"], PEN_HAND_SHA)

    def test_order_match_and_stamped_hand(self):
        stamped = doc()
        stamped["words"][3]["hand"] = True
        out = caption_doc_retime(stamped, [
            ("اللهم", 0.02, 0.47), ("اشرح", 0.52, 0.97),
            ("لي", 1.02, 1.47), ("صدري", 1.20, 2.20),
            ("ويسر", 2.02, 2.47), ("لي", 2.52, 2.97),
            ("أمري", 3.02, 3.47)])
        self.assertEqual(out["hand_ids"], ["w0004"])
        words = {w["id"]: w for w in out["doc"]["words"]}
        self.assertEqual(
            (words["w0004"]["start_s"], words["w0004"]["end_s"]),
            (1.5, 1.95))
        # تغطية جزئية بالمعرّف: غير الملموس يحتفظ بتوقيته.
        partial = caption_doc_retime(
            doc(),
            [{"id": "w0001", "start_s": 0.05, "end_s": 0.48}],
            hand_ids=("w0004",))
        audit = {a["id"]: a for a in partial["audit"]}
        self.assertEqual(audit["w0002"]["action"], "unchanged")
        self.assertEqual(audit["w0001"]["action"], "retimed")
        self.assertEqual(partial["unchanged_count"], 5)

    def test_bad_inputs_raise(self):
        cases = [
            ("unknown hand", lambda: caption_doc_retime(
                doc(), [], hand_ids=("w9999",))),
            ("duplicate hand", lambda: caption_doc_retime(
                doc(), [], hand_ids=("w0004", "w0004"))),
            ("unknown auto", lambda: caption_doc_retime(
                doc(), [{"id": "w9999", "start_s": 0.0,
                         "end_s": 0.4}])),
            ("duplicate auto", lambda: caption_doc_retime(
                doc(), [{"id": "w0001", "start_s": 0.0,
                         "end_s": 0.4},
                        {"id": "w0001", "start_s": 0.1,
                         "end_s": 0.5}])),
            ("mix id and order", lambda: caption_doc_retime(
                doc(), [{"id": "w0001", "start_s": 0.0,
                         "end_s": 0.4}, ("اشرح", 0.5, 0.9)])),
            ("exactly one per word", lambda: caption_doc_retime(
                doc(), [("اللهم", 0.0, 0.4)])),
            ("not a caption_doc", lambda: caption_doc_retime(
                {"kind": "nope"}, [])),
            ("min_duration_s", lambda: caption_doc_retime(
                doc(), [], min_duration_s=0)),
            ("min_duration_s", lambda: caption_doc_retime(
                doc(), [], min_duration_s=1.5)),
            ("auto timings need", lambda: caption_doc_retime(
                doc(), [{"id": "w0001", "start_s": 0.4,
                         "end_s": 0.4}])),
        ]
        for needle, fn in cases:
            with self.assertRaises(ValueError) as ctx:
                fn()
            self.assertIn(needle, str(ctx.exception))

    def test_conflict_reported_not_mangled(self):
        out = caption_doc_retime(
            doc(), auto(w0006=(2.95, 3.40)),
            hand_ids=("w0004", "w0007"))
        self.assertEqual(out["conflict_count"], 1)
        self.assertEqual(out["conflicts"][0]["id"], "w0006")
        words = {w["id"]: w for w in out["doc"]["words"]}
        self.assertEqual(
            (words["w0006"]["start_s"], words["w0006"]["end_s"]),
            (2.5, 2.95))
        spans = [(w["start_s"], w["end_s"])
                 for w in out["doc"]["words"]]
        self.assertTrue(all(b[0] >= a[1]
                            for a, b in zip(spans, spans[1:])))

    def test_min_duration_boundary(self):
        # معصور إلى 0.10 بالضبط يمرّ؛ 0.09 يصبح تعارضًا.
        ok = caption_doc_retime(
            doc(), auto(w0006=(2.90, 3.40)),
            hand_ids=("w0004", "w0007"))
        self.assertEqual(ok["conflict_count"], 0)
        audit = {a["id"]: a for a in ok["audit"]}
        self.assertEqual(audit["w0006"]["after"],
                         {"start_s": 2.9, "end_s": 3.0})
        bad = caption_doc_retime(
            doc(), auto(w0006=(2.91, 3.40)),
            hand_ids=("w0004", "w0007"))
        self.assertEqual(bad["conflict_count"], 1)

    def test_auto_text_differs_keeps_caption_text(self):
        timings = auto()
        timings[0] = dict(timings[0], word="اللهمم")
        out = caption_doc_retime(
            doc(), timings, hand_ids=("w0004", "w0007"))
        self.assertEqual(out["doc"]["words"][0]["word"], "اللهم")
        entry = out["audit"][0]
        self.assertEqual(entry["auto_word"], "اللهمم")
        self.assertEqual(entry["text_kept"], "اللهم")


class GateTests(unittest.TestCase):
    def test_good_ships(self):
        result = handtime.handtime_check(
            handtime.handtime_plan(bundle()))
        self.assertTrue(result["ok"])
        self.assertEqual(result["errors"], 0)
        self.assertEqual(result["warnings"], 0)
        self.assertIs(result["handtime_ready"], True)
        self.assertIs(result["complete"], True)
        self.assertIs(result["handtime_verified"], True)
        self.assertEqual(result["facts"]["hand_ids"],
                         ["w0004", "w0007"])
        self.assertEqual(result["facts"]["trimmed_count"], 3)
        self.assertEqual(result["facts"]["retimed_count"], 2)
        self.assertEqual(result["facts"]["sha256"], PEN_GOOD_SHA)
        self.assertEqual(
            (result["coverage"]["total"],
             result["coverage"]["enforced"]), (6, 6))

    def test_bad_eight_errors(self):
        timings = auto(w0006=(2.95, 3.40))
        measured = copy.deepcopy(caption_doc_retime(
            doc(), timings, hand_ids=("w0004", "w0007")))
        measured["doc"]["words"][3]["start_s"] = 1.42
        measured["sha256"] = "0" * 64
        measured["status"] = "failed"
        result = handtime.handtime_check(handtime.handtime_plan(
            bundle(auto_in=timings, measured=measured,
                   film={"name": ""}, label="")))
        self.assertEqual(result["errors"], 8)
        self.assertEqual(result["warnings"], 0)
        self.assertIs(result["handtime_ready"], False)
        self.assertEqual(codes(result), {
            "handtime-film-undeclared",
            "handtime-source-undeclared",
            "handtime-hand-changed",
            "handtime-overlap",
            "handtime-conflicts",
            "handtime-measured-mismatch",
            "handtime-sha-mismatch",
            "handtime-output-failed"})

    def test_warn_many_hand_boundary(self):
        # 4/7 = 57% فوق 50% يحذّر؛ 3/7 لا، و50% بالضبط لا.
        result = handtime.handtime_check(handtime.handtime_plan(
            bundle(hand=("w0001", "w0004", "w0005", "w0007"))))
        self.assertTrue(result["ok"])
        self.assertEqual(result["warnings"], 1)
        self.assertEqual(result["findings"][0]["code"],
                         "handtime-many-hand")
        self.assertIs(result["handtime_ready"], False)
        half_doc = caption_doc_build([
            ("أ", 0.0, 0.4), ("ب", 0.5, 0.9),
            ("ج", 1.0, 1.4), ("د", 1.5, 1.9)])
        half = {"film": {"name": "x"},
                "source": {"timings": "asr", "doc": half_doc,
                           "auto_timings": [],
                           "hand_ids": ["w0001", "w0003"]},
                "measured": caption_doc_retime(
                    half_doc, [], hand_ids=("w0001", "w0003")),
                "accepted": []}
        result = handtime.handtime_check(
            handtime.handtime_plan(half))
        self.assertNotIn("handtime-many-hand", codes(result))
        self.assertTrue(result["handtime_ready"])

    def test_warn_many_trims_and_text_differs(self):
        timings = auto()
        timings[1] = {"id": "w0002", "word": "اشرحح",
                      "start_s": 0.40, "end_s": 1.10}
        result = handtime.handtime_check(handtime.handtime_plan(
            bundle(auto_in=timings)))
        # w0002 مقصوصة من الطرفين تصبح رابعة القصّات (>=4).
        self.assertIn("handtime-many-edge-trims", codes(result))
        self.assertIn("handtime-auto-text-differs",
                      codes(result))
        self.assertTrue(result["ok"])
        self.assertIs(result["handtime_ready"], False)

    def test_no_hand_and_merge_bad(self):
        result = handtime.handtime_check(handtime.handtime_plan(
            bundle(hand=())))
        self.assertIn("handtime-no-hand-words", codes(result))
        self.assertIs(result["complete"], False)
        bad = bundle()
        bad["source"]["hand_ids"] = ["w9999"]
        result = handtime.handtime_check(
            handtime.handtime_plan(bad))
        self.assertIn("handtime-merge-bad", codes(result))

    def test_hand_retimed_and_order_and_audit(self):
        measured = copy.deepcopy(bundle()["measured"])
        measured["audit"][3]["action"] = "retimed"
        result = handtime.handtime_check(handtime.handtime_plan(
            bundle(measured=measured)))
        self.assertIn("handtime-hand-retimed", codes(result))
        self.assertIn("handtime-audit-bad", codes(result))
        measured = copy.deepcopy(bundle()["measured"])
        measured["doc"]["words"] = list(
            reversed(measured["doc"]["words"]))
        result = handtime.handtime_check(handtime.handtime_plan(
            bundle(measured=measured)))
        self.assertIn("handtime-order-broken", codes(result))

    def test_tamper_and_accepted(self):
        bad = bundle()
        bad["measured"] = copy.deepcopy(bad["measured"])
        bad["measured"]["sha256"] = "0" * 64
        result = handtime.handtime_check(
            handtime.handtime_plan(bad))
        self.assertEqual(codes(result),
                         {"handtime-sha-mismatch"})
        bad["accepted"] = [{
            "code": "handtime-sha-mismatch",
            "reason": "pin refreshed next run"}]
        waived = handtime.handtime_check(
            handtime.handtime_plan(bad))
        self.assertTrue(waived["ok"])
        self.assertEqual(waived["waived"],
                         ["handtime-sha-mismatch"])
        self.assertIs(waived["handtime_ready"], False)
        bad["accepted"] = [{"code": "nope", "reason": "x"}]
        result = handtime.handtime_check(
            handtime.handtime_plan(bad))
        self.assertIn("handtime-accept-unknown-code",
                      codes(result))
        bad["accepted"] = [{
            "code": "handtime-sha-mismatch", "reason": " "}]
        result = handtime.handtime_check(
            handtime.handtime_plan(bad))
        self.assertIn("handtime-accept-no-reason", codes(result))

    def test_hand_sha_and_status(self):
        bad = bundle()
        bad["measured"] = copy.deepcopy(bad["measured"])
        bad["measured"]["hand_sha256"] = "0" * 64
        bad["measured"]["status"] = "done"
        result = handtime.handtime_check(
            handtime.handtime_plan(bad))
        self.assertIn("handtime-hand-sha-mismatch",
                      codes(result))
        self.assertIn("handtime-status-unknown", codes(result))
        self.assertIs(result["complete"], False)

    def test_report_text_coverage_constants(self):
        report = handtime.handtime_report(
            handtime.handtime_plan(bundle()))
        self.assertEqual(report["by_code"], {})
        self.assertIn("handtime_ready=True", report["text"])
        self.assertIn("SHIPS", report["text"])
        cov = handtime.handtime_coverage()
        self.assertEqual((cov["total"], cov["enforced"]), (6, 6))
        self.assertEqual(cov["guarantees"], [
            "declared", "hand_kept", "retimed", "edges",
            "conflicts", "output"])
        self.assertEqual(cov["pipeline"][-1]["stage"], "resolve")
        self.assertEqual(cov["pipeline"][-1]["status"], "new")
        self.assertEqual(handtime.HANDTIME_STATUSES,
                         ("completed", "failed"))
        self.assertEqual(handtime.HANDTIME_MIN_DURATION_S, 0.10)
        self.assertEqual(handtime.HANDTIME_HAND_SHARE_WARN, 0.50)
        self.assertEqual(handtime.HANDTIME_TRIMS_WARN, 4)
        with self.assertRaises(ValueError):
            handtime.handtime_check({"kind": "nope"})
        with self.assertRaises(ValueError):
            handtime.handtime_plan([])


class RegistrationTests(unittest.TestCase):
    def test_registered_164(self):
        self.assertIn("film.handtime", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 167)

    def test_plan_trigger(self):
        steps = core.plan("توقيت يدوي handtime retime")["steps"]
        self.assertIn("film.handtime",
                      [s["id"] for s in steps])

    def test_handler_retime_mode(self):
        out = core.execute("film.handtime", {
            "film": {"name": "dua-reel-v3"},
            "timings": "faster-whisper re-align",
            "doc": doc(), "auto_timings": auto(),
            "hand_ids": ["w0004", "w0007"]})["result"]
        self.assertEqual(out["mode"], "retime")
        self.assertTrue(out["handtime_ready"])
        self.assertEqual(out["facts"]["sha256"], PEN_GOOD_SHA)
        self.assertEqual(out["conflicts"], [])
        words = {w["id"]: w for w in out["doc"]["words"]}
        self.assertEqual(words["w0004"]["start_s"], 1.5)

    def test_handler_words_mode(self):
        out = core.execute("film.handtime", {
            "film": {"name": "dua-reel-v3"},
            "timings": "faster-whisper re-align",
            "words": [("اللهم", 0.0, 0.45), ("صدري", 0.5, 0.95)],
            "auto_timings": [
                {"id": "w0001", "start_s": 0.02, "end_s": 0.47},
                {"id": "w0002", "start_s": 0.40, "end_s": 1.10}],
            "hand_ids": ["w0002"]})["result"]
        self.assertEqual(out["mode"], "retime")
        self.assertTrue(out["handtime_ready"])

    def test_handler_declared_mode_and_bad_payload(self):
        out = core.execute("film.handtime", bundle())["result"]
        self.assertEqual(out["mode"], "declared")
        self.assertTrue(out["handtime_ready"])
        with self.assertRaises(ValueError):
            core.execute("film.handtime", {"film": {}})

    def test_demo_json_hash(self):
        with open("examples/handtime_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 163)
        self.assertTrue(demo["handtime_success"]
                        ["handtime_ready"])
        self.assertEqual(
            demo["handtime_success"]["facts"]["sha256"],
            PEN_GOOD_SHA)
        self.assertEqual(demo["handtime_warnings"]["warnings"], 1)
        self.assertEqual(demo["handtime_failure"]["errors"], 8)
        self.assertEqual(demo["sample_merge"]["sha256"],
                         PEN_GOOD_SHA)
        self.assertEqual(demo["sample_merge"]["hand_sha256"],
                         PEN_HAND_SHA)
        body = {k: v for k, v in demo.items() if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, sort_keys=True, separators=(",", ":"),
            ensure_ascii=False).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)


if __name__ == "__main__":
    unittest.main()
