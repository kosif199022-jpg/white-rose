"""اختبارات بوابة codeswitch (film.codeswitch).

الحالة الجيدة والسيئة والتحذيرية بأرقام مرجع القلم حرفيًا
(دلتا ae327b6 حتى ed9172c): الجيدة 3 نطاقات/تبديلان/8
كلمات/3.786ث وهاش e926adc4، التحذيرية 6/5/10/4.476ث
وهاش ef75905d وتحذيران، والسيئة 9 أخطاء + تحذيران.
"""

import copy
import hashlib
import json
import unittest

from white_rose import codeswitch, core
from white_rose.codeswitch import codeswitch_spans

GOOD = ("يَا رَبِّ قَلْبِي مَعَاكْ دَايْمًا "
        "forever يَا حَبِيبِي")
BAD = ("love يا heart forever قلبي tonight always معاك "
       "dream shine حبيبي 123 forever tonight")
WARN = ("يَا رَبِّ always قَلْبِي مَعَاكْ forever "
        "يَا حَبِيبِي tonight always")
PEN_GOOD_SHA = ("e926adc4a764eca4aa6bde0f4a1b8b1671c55b325"
                "ab22bf3013dbd5ebba03e59")
PEN_WARN_SHA = ("ef75905d47c63f246200d7b912440a508449f9cb9"
                "baff2feff2d2810583592db")


def bundle(text=GOOD, measured=None, film=None, source=None,
           dialect="egyptian", status=None, rate=None):
    if measured is None:
        measured = codeswitch_spans(
            text, dialect=dialect
            if dialect in ("msa", "egyptian") else "egyptian")
    out = {"film": film or {"name": "dua-reel-v3"},
           "source": ("lyric sheet v2" if source is None
                      else source),
           "text": text, "dialect": dialect,
           "measured": measured,
           "status": status or measured.get("status"),
           "accepted": []}
    if rate is not None:
        out["rate"] = rate
    return out


def codes(result):
    return {f["code"] for f in result["findings"]}


class SpanTests(unittest.TestCase):
    def test_tiles_verbatim_and_offsets(self):
        for text in (GOOD, BAD, "  hello, يا رَبِّ! 123  ",
                     "!!!", "don't يا رَبِّ well-known 3.14"):
            m = codeswitch_spans(text)
            self.assertEqual(
                "".join(s["text"] for s in m["spans"]), text)
            pos = 0
            for span in m["spans"]:
                self.assertEqual(span["start"], pos)
                self.assertEqual(
                    text[span["start"]:span["end"]],
                    span["text"])
                pos = span["end"]
            self.assertEqual(pos, len(text))
            self.assertEqual(len(m["sha256"]), 64)

    def test_good_matches_pen_reference(self):
        m = codeswitch_spans(GOOD)
        self.assertEqual(
            [s["lang"] for s in m["spans"]],
            ["ar-EG", "en", "ar-EG"])
        self.assertEqual(m["span_count"], 3)
        self.assertEqual(m["switch_count"], 2)
        self.assertEqual(
            [(p["offset"], p["from_lang"], p["to_lang"])
             for p in m["switch_points"]],
            [(35, "ar-EG", "en"), (43, "en", "ar-EG")])
        self.assertEqual(m["word_count"], 8)
        self.assertEqual(m["arabic_words"], 7)
        self.assertEqual(m["latin_words"], 1)
        self.assertEqual(m["arabic_share"], 0.875)
        self.assertEqual(m["latin_share"], 0.125)
        self.assertEqual(m["duration_s"], 3.786)
        self.assertEqual(m["vocal_ratio"], 1.0)
        self.assertEqual(m["digit_count"], 0)
        self.assertFalse(m["has_digits"])
        self.assertEqual(m["sha256"], PEN_GOOD_SHA)
        self.assertEqual(m["spans"][0]["duration_s"], 2.186)
        self.assertEqual(
            m["spans"][0]["said"],
            "jaː rabb ʔalbiː maʕaːk daːjmaː")
        self.assertEqual(m["spans"][1]["syllable_count"], 3)
        self.assertEqual(m["spans"][1]["duration_s"], 0.66)
        self.assertEqual(m["spans"][2]["duration_s"], 0.94)

    def test_warn_matches_pen_reference(self):
        m = codeswitch_spans(WARN)
        self.assertEqual(m["span_count"], 6)
        self.assertEqual(m["switch_count"], 5)
        self.assertEqual(m["word_count"], 10)
        self.assertEqual(m["duration_s"], 4.476)
        self.assertEqual(m["arabic_share"], 0.6)
        self.assertEqual(m["latin_share"], 0.4)
        self.assertEqual(m["sha256"], PEN_WARN_SHA)

    def test_msa_lang_and_dialect_aliases(self):
        msa = codeswitch_spans(GOOD, dialect="msa")
        self.assertEqual(msa["spans"][0]["lang"], "ar")
        self.assertEqual(msa["dialect"], "msa")
        eg = codeswitch_spans(GOOD, dialect="مصري")
        self.assertEqual(eg["dialect"], "egyptian")
        self.assertEqual(eg["sha256"], PEN_GOOD_SHA)

    def test_rate_scales_durations(self):
        m = codeswitch_spans(GOOD)
        fast = codeswitch_spans(GOOD, rate=2.0)
        self.assertLess(
            abs(fast["duration_s"] * 2 - m["duration_s"]),
            0.01)
        slow = codeswitch_spans(GOOD, rate=0.5)
        self.assertLess(
            abs(slow["duration_s"] - m["duration_s"] * 2),
            0.01)
        # خارج نطاق الفونيمات 0.5–2.0 يُعاد تحجيمه لا يُرفض.
        faster = codeswitch_spans(GOOD, rate=4.0)
        self.assertLess(
            abs(faster["duration_s"] * 4 - m["duration_s"]),
            0.01)

    def test_digits_and_unvocalised_flagged(self):
        m = codeswitch_spans("اشرح لي صدري 123 forever")
        self.assertEqual([s["kind"] for s in m["spans"]],
                         ["arabic", "digits", "latin"])
        digits = m["spans"][1]
        self.assertEqual(digits["lang"], "num")
        self.assertEqual(digits["digit_count"], 3)
        self.assertEqual(digits["duration_s"], 0.96)
        self.assertTrue(m["has_digits"])
        self.assertTrue(m["spans"][0]["unvocalised"])
        self.assertGreater(m["unvocalised_arabic_share"], 0.5)

    def test_punctuation_attaches_never_own_span(self):
        punct = codeswitch_spans("hello, يا رَبِّ!")
        self.assertEqual([s["kind"] for s in punct["spans"]],
                         ["latin", "arabic"])
        only = codeswitch_spans("!!!")
        self.assertEqual(only["span_count"], 1)
        self.assertEqual(only["spans"][0]["kind"], "other")
        self.assertEqual(only["spans"][0]["duration_s"], 0.35)
        self.assertEqual(only["word_count"], 0)

    def test_connectors_stay_one_word(self):
        m = codeswitch_spans("don't stop well-known")
        self.assertEqual(m["span_count"], 1)
        self.assertEqual(m["word_count"], 3)
        num = codeswitch_spans("3.14")
        self.assertEqual(num["word_count"], 1)
        self.assertEqual(num["digit_count"], 3)

    def test_syllable_model_edges(self):
        cases = {"forever": 3, "love": 1, "shine": 1,
                 "table": 2, "always": 2, "tonight": 2,
                 "heart": 1, "rhythm": 1, "queue": 1}
        for word, expected in cases.items():
            m = codeswitch_spans(word)
            self.assertEqual(
                m["spans"][0]["syllable_count"], expected,
                word)

    def test_bad_inputs_raise(self):
        for bad in ("", "   ", None, 42):
            with self.assertRaises(ValueError):
                codeswitch_spans(bad)
        with self.assertRaises(ValueError):
            codeswitch_spans(GOOD, dialect="levantine")
        for rate in (0, -1.0, "fast", float("inf"),
                     float("nan")):
            with self.assertRaises(ValueError):
                codeswitch_spans(GOOD, rate=rate)


class GateTests(unittest.TestCase):
    def test_good_ships(self):
        result = codeswitch.codeswitch_check(
            codeswitch.codeswitch_plan(bundle()))
        self.assertTrue(result["ok"])
        self.assertEqual(result["errors"], 0)
        self.assertEqual(result["warnings"], 0)
        self.assertTrue(result["codeswitch_ready"])
        self.assertTrue(result["complete"])
        self.assertTrue(result["codeswitch_verified"])
        self.assertEqual(result["facts"]["switch_count"], 2)
        self.assertEqual(result["facts"]["langs"],
                         ["ar-EG", "en", "ar-EG"])
        self.assertEqual(result["facts"]["sha256"],
                         PEN_GOOD_SHA)
        self.assertEqual(
            (result["coverage"]["total"],
             result["coverage"]["enforced"]), (6, 6))

    def test_bad_blocked_nine_errors_two_warnings(self):
        measured = copy.deepcopy(codeswitch_spans(BAD))
        measured["spans"][1]["text"] = "يااا"
        measured["sha256"] = "0" * 64
        measured["status"] = "failed"
        result = codeswitch.codeswitch_check(
            codeswitch.codeswitch_plan(bundle(
                text=BAD, measured=measured,
                film={"name": ""}, source="")))
        self.assertFalse(result["ok"])
        self.assertEqual(result["errors"], 9)
        self.assertEqual(result["warnings"], 2)
        self.assertFalse(result["codeswitch_ready"])
        self.assertEqual(codes(result), {
            "codeswitch-film-undeclared",
            "codeswitch-source-undeclared",
            "codeswitch-verbatim-broken",
            "codeswitch-span-offsets",
            "codeswitch-measured-mismatch",
            "codeswitch-switch-density",
            "codeswitch-latin-heavy",
            "codeswitch-unvocalised-arabic",
            "codeswitch-digits-present",
            "codeswitch-sha-mismatch",
            "codeswitch-output-failed"})
        self.assertEqual(result["facts"]["span_count"], 10)
        self.assertEqual(result["facts"]["switch_count"], 9)
        self.assertEqual(result["facts"]["word_count"], 14)
        self.assertEqual(result["facts"]["duration_s"], 5.75)
        self.assertEqual(result["facts"]["latin_share"],
                         0.642857)
        self.assertEqual(result["facts"]["vocal_ratio"],
                         0.133333)
        self.assertEqual(result["facts"]["digit_count"], 3)

    def test_warn_many_switches_latin_share(self):
        result = codeswitch.codeswitch_check(
            codeswitch.codeswitch_plan(bundle(text=WARN)))
        self.assertTrue(result["ok"])
        self.assertEqual(result["errors"], 0)
        self.assertEqual(result["warnings"], 2)
        self.assertEqual(codes(result), {
            "codeswitch-many-switches",
            "codeswitch-latin-share"})
        self.assertFalse(result["codeswitch_ready"])
        self.assertFalse(result["codeswitch_verified"])
        self.assertTrue(result["complete"])

    def test_declared_errors(self):
        result = codeswitch.codeswitch_check(
            codeswitch.codeswitch_plan(
                {"film": {}, "source": "", "text": "",
                 "measured": {}, "accepted": []}))
        self.assertTrue({
            "codeswitch-film-undeclared",
            "codeswitch-source-undeclared",
            "codeswitch-text-undeclared",
            "codeswitch-dialect-undeclared",
            "codeswitch-status-unknown"} <= codes(result))
        unknown = codeswitch.codeswitch_check(
            codeswitch.codeswitch_plan(
                bundle(dialect="levantine")))
        self.assertIn("codeswitch-dialect-unknown",
                      codes(unknown))
        invalid = codeswitch.codeswitch_check(
            codeswitch.codeswitch_plan(bundle(rate=0)))
        self.assertIn("codeswitch-text-invalid",
                      codes(invalid))

    def test_tamper_and_accepted(self):
        b = bundle()
        b["measured"] = copy.deepcopy(b["measured"])
        b["measured"]["sha256"] = "0" * 64
        result = codeswitch.codeswitch_check(
            codeswitch.codeswitch_plan(b))
        self.assertEqual(codes(result),
                         {"codeswitch-sha-mismatch"})
        b["accepted"] = [{
            "code": "codeswitch-sha-mismatch",
            "reason": "pin refreshed next run"}]
        waived = codeswitch.codeswitch_check(
            codeswitch.codeswitch_plan(b))
        self.assertTrue(waived["ok"])
        self.assertEqual(waived["waived"],
                         ["codeswitch-sha-mismatch"])
        self.assertFalse(waived["codeswitch_ready"])
        b["accepted"] = [{"code": "nope", "reason": "x"}]
        bad = codeswitch.codeswitch_check(
            codeswitch.codeswitch_plan(b))
        self.assertIn("codeswitch-accept-unknown-code",
                      codes(bad))
        b["accepted"] = [{
            "code": "codeswitch-sha-mismatch", "reason": ""}]
        noreason = codeswitch.codeswitch_check(
            codeswitch.codeswitch_plan(b))
        self.assertIn("codeswitch-accept-no-reason",
                      codes(noreason))

    def test_source_dict_form(self):
        b = bundle()
        b["source"] = {"label": "lyric sheet v2",
                       "text": GOOD, "dialect": "egyptian"}
        del b["text"], b["dialect"]
        result = codeswitch.codeswitch_check(
            codeswitch.codeswitch_plan(b))
        self.assertTrue(result["codeswitch_ready"])

    def test_constants_and_coverage(self):
        self.assertEqual(
            [g[0] for g in codeswitch.CODESWITCH_GUARANTEES],
            ["declared", "verbatim", "timing", "density",
             "balance", "output"])
        self.assertEqual(codeswitch.CODESWITCH_STATUSES,
                         ("completed", "failed"))
        self.assertLess(codeswitch.CODESWITCH_SWITCH_WARN,
                        codeswitch.CODESWITCH_SWITCH_MAX)
        self.assertLess(codeswitch.CODESWITCH_LATIN_WARN,
                        codeswitch.CODESWITCH_LATIN_MAX)
        self.assertEqual(codeswitch.CODESWITCH_EN_SYLLABLE_S,
                         0.22)
        self.assertEqual(codeswitch.CODESWITCH_DIGIT_S, 0.32)
        cov = codeswitch.codeswitch_coverage()
        self.assertEqual(cov["pipeline"][-1]["stage"], "sing")
        self.assertEqual(cov["pipeline"][-1]["status"], "new")

    def test_report_and_text(self):
        report = codeswitch.codeswitch_report(
            codeswitch.codeswitch_plan(bundle(text=WARN)))
        self.assertEqual(report["by_code"], {
            "codeswitch-many-switches": 1,
            "codeswitch-latin-share": 1})
        self.assertIn("codeswitch_ready=False",
                      report["text"])
        with self.assertRaises(ValueError):
            codeswitch.codeswitch_check({"kind": "nope"})

    def test_handler_segment_mode(self):
        out = core.execute("film.codeswitch", {
            "film": {"name": "dua-reel-v3"},
            "source": "lyric sheet v2",
            "text": GOOD, "dialect": "egyptian"})["result"]
        self.assertEqual(out["mode"], "segment")
        self.assertTrue(out["codeswitch_ready"])
        self.assertEqual(len(out["spans"]), 3)
        self.assertEqual(out["measured"]["sha256"],
                         PEN_GOOD_SHA)

    def test_handler_declared_mode_and_bad_payload(self):
        out = core.execute("film.codeswitch",
                           bundle())["result"]
        self.assertEqual(out["mode"], "declared")
        self.assertTrue(out["codeswitch_ready"])
        with self.assertRaises(ValueError):
            core.execute("film.codeswitch", {"film": {}})

    def test_plan_trigger(self):
        plan = core.plan("سطر مختلط عربي انجليزي codeswitch")
        ids = [s["id"] for s in plan["steps"]]
        self.assertIn("film.codeswitch", ids)

    def test_demo_json_hash(self):
        with open("examples/codeswitch_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 164)
        self.assertTrue(demo["codeswitch_success"]
                        ["codeswitch_ready"])
        self.assertEqual(
            demo["codeswitch_success"]["facts"]["sha256"],
            PEN_GOOD_SHA)
        self.assertEqual(demo["codeswitch_warnings"]
                         ["warnings"], 2)
        self.assertEqual(demo["codeswitch_failure"]
                         ["errors"], 9)
        self.assertEqual(demo["codeswitch_failure"]
                         ["warnings"], 2)
        self.assertEqual(demo["sample_spans"]["sha256"],
                         PEN_GOOD_SHA)
        body = {k: v for k, v in demo.items() if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, sort_keys=True, separators=(",", ":"),
            ensure_ascii=False).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)


if __name__ == "__main__":
    unittest.main()
