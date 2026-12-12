"""اختبارات بوابة مستند الترجمة القابل للتحرير
film.wordcaps (دلتا القلم بعد fb2fbb1 حتى 37629ab)."""

import copy
import hashlib
import json
import unittest

from white_rose import core, wordcaps

WORDS = [("اللهم", 0.4, 0.85), ("اشرح", 0.9, 1.3),
         ("صدرى", 1.35, 1.75), ("ويسر", 2.4, 2.8),
         ("لي", 2.85, 3.05), ("أمري", 3.1, 3.55),
         ("واحلل", 4.6, 5.05), ("عقدة", 5.1, 5.5),
         ("من", 5.55, 5.75), ("لساني", 5.8, 6.3)]
SPEECH = [(0.38, 1.78), (2.38, 3.58), (4.58, 6.32)]
EDITS = [{"id": "w0003", "word": "صدري"}]
# هاش حالة القلم الجيدة في proof ‏film_wordcaps_report.json:
# نفس المدخلات تعيد إنتاجه حرفيًا في الوردة.
PEN_GOOD_SHA = ("5cebd32a5f11d07d1c588030ae4fe0688d36053a56"
                "e18ea3e05de43a026ada1b")


def bundle(words=None, speech=None, edits=None, **over):
    words = WORDS if words is None else words
    speech = SPEECH if speech is None else speech
    edits = EDITS if edits is None else edits
    base = {"film": {"name": "dua-reel"},
            "source": {"timings": "dua-whisper.json",
                       "word_timings": words,
                       "speech_segments": speech,
                       "edits": edits},
            "measured": wordcaps.caption_doc_render(
                words, speech, edits)}
    base.update(over)
    return base


def codes(plan):
    return [f["code"] for f in plan["findings"]]


class DocTests(unittest.TestCase):
    def test_build_stable_ids_and_merged_speech(self):
        doc = wordcaps.caption_doc_build(
            WORDS, [(0.38, 1.0), (0.9, 1.78)] + SPEECH[1:])
        self.assertEqual(doc["kind"], "caption_doc")
        self.assertEqual(doc["version"], 1)
        self.assertEqual([w["id"] for w in doc["words"]],
                         ["w%04d" % i for i in range(1, 11)])
        self.assertEqual(doc["speech_segments"][0],
                         {"start_s": 0.38, "end_s": 1.78})
        self.assertEqual(len(doc["speech_segments"]), 3)

    def test_build_dict_inputs(self):
        doc = wordcaps.caption_doc_build(
            [{"word": "اللهم", "start_s": 0.4, "end_s": 0.85}],
            [{"start_s": 0.38, "end_s": 0.9}])
        self.assertEqual(doc["words"][0]["word"], "اللهم")

    def test_build_rejects_bad_timings(self):
        for bad in ([], [("", 0.0, 0.5)], [("أ", -0.1, 0.5)],
                    [("أ", 0.5, 0.5)],
                    [("أ", 0.0, 0.6), ("ب", 0.5, 0.9)]):
            with self.assertRaises(ValueError):
                wordcaps.caption_doc_build(bad, SPEECH)

    def test_build_rejects_bad_speech(self):
        with self.assertRaises(ValueError):
            wordcaps.caption_doc_build(WORDS, [(1.0, 1.0)])

    def test_apply_audit_field_level(self):
        doc = wordcaps.caption_doc_build(WORDS, SPEECH)
        out = wordcaps.caption_doc_apply(
            doc, [{"id": "w0003", "word": "صدري",
                   "end_s": 1.8}])
        self.assertEqual(out["changed_ids"], ["w0003"])
        self.assertEqual(out["unchanged_count"], 9)
        self.assertEqual(out["audit"], [
            {"id": "w0003", "field": "word",
             "before": "صدرى", "after": "صدري"},
            {"id": "w0003", "field": "end_s",
             "before": 1.75, "after": 1.8}])
        # المستند المدخل لا يُمسّ
        self.assertEqual(doc["words"][2]["word"], "صدرى")

    def test_apply_rejects_silent_or_bad_edits(self):
        doc = wordcaps.caption_doc_build(WORDS, SPEECH)
        for bad in ([{"id": "w9999", "word": "x"}],
                    [{"id": "w0003", "word": "صدري"},
                     {"id": "w0003", "word": "صدري"}],
                    [{"id": "w0003", "word": "  "}],
                    [{"id": "w0003", "word": "صدرى"}],
                    [{"id": "w0003"}],
                    [{"id": "w0003", "start_s": 0.5}],
                    [{"id": "w0003", "end_s": 1.35}]):
            with self.assertRaises(ValueError):
                wordcaps.caption_doc_apply(doc, bad)

    def test_apply_rejects_non_doc(self):
        with self.assertRaises(ValueError):
            wordcaps.caption_doc_apply({"kind": "x"}, [])


class RenderTests(unittest.TestCase):
    def test_render_reproduces_pen_good_case(self):
        m = wordcaps.caption_doc_render(WORDS, SPEECH, EDITS)
        self.assertEqual(m["status"], "completed")
        self.assertEqual(m["word_count"], 10)
        self.assertEqual(m["cue_count"], 3)
        self.assertEqual(m["changed_ids"], ["w0003"])
        self.assertEqual(m["unchanged_count"], 9)
        self.assertEqual(m["max_drift_s"], 0.0)
        self.assertIs(m["verbatim"], True)
        self.assertEqual(m["sha256"], PEN_GOOD_SHA)
        cov = m["coverage"]
        self.assertEqual(cov["speech_total_s"], 4.34)
        self.assertEqual(cov["covered_s"], 3.85)
        self.assertEqual(cov["uncovered_s"], 0)
        self.assertEqual(cov["uncovered_ratio"], 0.0)
        self.assertEqual(cov["max_uncovered_span_s"], 0.05)
        self.assertEqual(cov["outside_speech_s"], 0.0)
        self.assertIn("صدري", m["vtt"])
        self.assertNotIn("صدرى", m["vtt"])

    def test_gap_tolerance_breath_not_missing(self):
        # فجوة تنفّس 0.1ث داخل الكلام لا تُحسب غير مغطّاة
        m = wordcaps.caption_doc_render(
            [("أ", 0.0, 0.4), ("ب", 0.5, 0.9)], [(0.0, 0.9)], [])
        self.assertEqual(m["coverage"]["uncovered_s"], 0)
        self.assertEqual(
            m["coverage"]["max_uncovered_span_s"], 0.1)

    def test_uncovered_measured(self):
        m = wordcaps.caption_doc_render(
            WORDS, SPEECH + [(7.0, 7.35)], EDITS)
        self.assertEqual(m["coverage"]["uncovered_s"], 0.35)
        self.assertEqual(m["coverage"]["uncovered_ratio"],
                         0.074627)


class GateTests(unittest.TestCase):
    def test_good_ready(self):
        plan = wordcaps.wordcaps_plan(bundle())
        self.assertEqual(plan["errors"], 0)
        self.assertEqual(plan["warnings"], 0)
        self.assertTrue(plan["wordcaps_ready"])
        self.assertTrue(plan["complete"])
        self.assertTrue(plan["wordcaps_verified"])
        self.assertEqual(plan["facts"]["sha256"], PEN_GOOD_SHA)
        report = wordcaps.wordcaps_report(plan)
        self.assertIn("SHIPS", report["text"])
        self.assertEqual(report["by_code"], {})

    def test_undeclared(self):
        plan = wordcaps.wordcaps_plan(
            bundle(film={}, source={"word_timings": WORDS,
                                    "speech_segments": SPEECH,
                                    "edits": EDITS}))
        self.assertIn("wordcaps-film-undeclared", codes(plan))
        self.assertIn("wordcaps-source-undeclared", codes(plan))
        self.assertFalse(plan["complete"])
        self.assertFalse(plan["wordcaps_ready"])

    def test_tampered_document_and_audit(self):
        b = bundle()
        b["measured"] = copy.deepcopy(b["measured"])
        b["measured"]["doc"]["words"][0]["word"] = "غيرها"
        b["measured"]["audit"] = []
        plan = wordcaps.wordcaps_plan(b)
        self.assertIn("wordcaps-document-bad", codes(plan))
        self.assertIn("wordcaps-edits-bad", codes(plan))

    def test_bad_declared_edits(self):
        b = bundle()
        b["source"]["edits"] = [{"id": "w9999", "word": "x"}]
        plan = wordcaps.wordcaps_plan(b)
        self.assertIn("wordcaps-document-bad", codes(plan))
        self.assertFalse(plan["complete"])

    def test_many_edits_warning(self):
        edits = [{"id": "w%04d" % i, "word": "كلمة%d" % i}
                 for i in (1, 2, 3)]
        plan = wordcaps.wordcaps_plan(bundle(edits=edits))
        self.assertIn("wordcaps-many-edits", codes(plan))
        self.assertEqual(plan["errors"], 0)
        self.assertFalse(plan["wordcaps_ready"])

    def test_coverage_claim_mismatch(self):
        b = bundle()
        b["measured"] = copy.deepcopy(b["measured"])
        b["measured"]["coverage"]["uncovered_s"] = 9.9
        plan = wordcaps.wordcaps_plan(b)
        self.assertIn("wordcaps-coverage-bad", codes(plan))

    def test_no_speech_unprovable(self):
        plan = wordcaps.wordcaps_plan(bundle(speech=[]))
        self.assertIn("wordcaps-no-speech", codes(plan))
        self.assertFalse(plan["complete"])

    def test_speech_gap_warning(self):
        plan = wordcaps.wordcaps_plan(
            bundle(speech=SPEECH + [(7.0, 7.35)]))
        self.assertEqual(codes(plan), ["wordcaps-speech-gap"])
        self.assertTrue(plan["ok"])
        self.assertFalse(plan["wordcaps_ready"])
        self.assertEqual(plan["facts"]["uncovered_ratio"],
                         0.074627)

    def test_speech_uncovered_error(self):
        plan = wordcaps.wordcaps_plan(
            bundle(speech=SPEECH + [(7.0, 9.0)]))
        self.assertIn("wordcaps-speech-uncovered", codes(plan))
        self.assertFalse(plan["ok"])

    def test_render_and_sha_tamper(self):
        b = bundle()
        b["measured"] = copy.deepcopy(b["measured"])
        b["measured"]["vtt"] += "tamper\n"
        b["measured"]["sha256"] = "0" * 64
        plan = wordcaps.wordcaps_plan(b)
        self.assertIn("wordcaps-render-bad", codes(plan))
        self.assertIn("wordcaps-sha-mismatch", codes(plan))
        self.assertFalse(plan["complete"])

    def test_status_unknown_and_failed(self):
        for status, code in (("running",
                              "wordcaps-status-unknown"),
                             ("failed", "wordcaps-output-failed")):
            b = bundle()
            b["measured"] = dict(b["measured"], status=status)
            self.assertIn(code, codes(wordcaps.wordcaps_plan(b)))

    def test_accepted_waiver_rules(self):
        b = bundle(speech=SPEECH + [(7.0, 7.35)])
        b["accepted"] = [{"code": "wordcaps-speech-gap",
                          "reason": "فجوة مقصودة"}]
        plan = wordcaps.wordcaps_plan(b)
        self.assertEqual(plan["waived"], ["wordcaps-speech-gap"])
        self.assertEqual(plan["warnings"], 0)
        # التحذير المُعفى ما زال يسحب التحقق والجاهزية
        self.assertFalse(plan["wordcaps_ready"])
        b["accepted"] = [{"code": "wordcaps-speech-gap"}]
        self.assertIn("wordcaps-accept-no-reason",
                      codes(wordcaps.wordcaps_plan(b)))
        b["accepted"] = [{"code": "wordcaps-nope",
                          "reason": "x"}]
        self.assertIn("wordcaps-accept-unknown-code",
                      codes(wordcaps.wordcaps_plan(b)))

    def test_check_rederives_not_trusts(self):
        plan = wordcaps.wordcaps_plan(bundle())
        plan["findings"] = [{"code": "fake", "severity": "error",
                             "message": "x", "hint": "y",
                             "guarantee": "z"}]
        self.assertEqual(wordcaps.wordcaps_check(plan)["errors"], 0)
        with self.assertRaises(ValueError):
            wordcaps.wordcaps_check({"kind": "nope"})
        with self.assertRaises(ValueError):
            wordcaps.wordcaps_plan("nope")

    def test_coverage_guarantees(self):
        cov = wordcaps.wordcaps_coverage()
        self.assertEqual((cov["total"], cov["enforced"]), (6, 6))
        self.assertEqual(cov["guarantees"],
                         ["declared", "document", "edits",
                          "coverage", "render", "output"])
        self.assertEqual(cov["pipeline"][-1]["stage"], "burn-in")
        self.assertEqual(cov["pipeline"][-1]["status"], "new")


class RegistrationTests(unittest.TestCase):
    def test_registered_159(self):
        self.assertIn("film.wordcaps", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 367)

    def test_plan_trigger(self):
        steps = core.plan(
            "wordcaps مستند ترجمة قابل للتحرير")["steps"]
        self.assertIn("film.wordcaps", [s["id"] for s in steps])

    def test_handler_render_mode(self):
        out = core.execute("film.wordcaps", {
            "film": {"name": "dua-reel"},
            "source": {"timings": "dua-whisper.json"},
            "words": [list(w) for w in WORDS],
            "speech_segments": [list(s) for s in SPEECH],
            "edits": EDITS})["result"]
        self.assertEqual(out["mode"], "render")
        self.assertTrue(out["wordcaps_ready"])
        self.assertEqual(out["audit"][0]["after"], "صدري")
        self.assertIn("صدري", out["vtt"])

    def test_handler_declared_mode_and_bad_payload(self):
        out = core.execute("film.wordcaps", bundle())["result"]
        self.assertEqual(out["mode"], "declared")
        with self.assertRaises(ValueError):
            core.execute("film.wordcaps", {"film": {}})

    def test_demo_json_hash(self):
        with open("examples/wordcaps_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 159)
        self.assertTrue(demo["wordcaps_success"]["wordcaps_ready"])
        self.assertEqual(
            demo["wordcaps_success"]["facts"]["sha256"],
            PEN_GOOD_SHA)
        self.assertEqual(demo["wordcaps_warnings"]["warnings"], 1)
        self.assertEqual(demo["wordcaps_failure"]["errors"], 8)
        body = {k: v for k, v in demo.items() if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, sort_keys=True, separators=(",", ":"),
            ensure_ascii=False).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)


if __name__ == "__main__":
    unittest.main()
