"""اختبارات بوابة تجميع ترجمة الكلمات المؤقّتة
film.word_caption (دلتا القلم بعد 4665e19 حتى 09ed1ee مؤقتًا)."""

import hashlib
import unittest

from white_rose import core, word_caption

WORDS = ["اللهم", "ارحمنا", "برحمتك", "الواسعة", "يا",
         "أرحم", "الراحمين", "واغفر", "لنا", "ذنوبنا"]


def timings(step=0.4, dur=0.35, words=None):
    out, at = [], 0.0
    for i, word in enumerate(words or WORDS):
        if i == 6:
            at += 0.55
        out.append((word, round(at, 3), round(at + dur, 3)))
        at += step
    return out


def bundle(words=None, **over):
    base = {"film": {"name": "dua-reel-v3"},
            "source": {"timings": "dua-whisper.json"},
            "measured": word_caption.word_caption_compile(
                words if words is not None else timings())}
    base.update(over)
    return base


def codes(plan):
    return [f["code"] for f in plan["findings"]]


class CompileTests(unittest.TestCase):
    def test_roundtrip_verbatim_zero_drift(self):
        m = word_caption.word_caption_compile(timings())
        self.assertEqual(m["status"], "completed")
        self.assertEqual(m["word_count"], 10)
        self.assertEqual(m["cue_count"], 2)
        self.assertEqual(m["max_drift_s"], 0.0)
        self.assertIs(m["verbatim"], True)
        self.assertLessEqual(m["max_cps"], 17.0)

    def test_vtt_inline_word_stamps(self):
        m = word_caption.word_caption_compile(timings())
        self.assertTrue(m["vtt"].startswith("WEBVTT"))
        self.assertIn("<00:00:00.400>", m["vtt"])
        self.assertIn("00:00:00.000 --> 00:00:02.350", m["vtt"])
        self.assertIn("00:00:02.950 --> 00:00:04.500", m["vtt"])

    def test_srt_twin_comma_stamps(self):
        m = word_caption.word_caption_compile(timings())
        self.assertIn("00:00:00,000 --> 00:00:02,350", m["srt"])
        self.assertIn("اللهم ارحمنا برحمتك الواسعة يا أرحم",
                      m["srt"])
        self.assertNotIn("<00:", m["srt"])

    def test_sha_pins_both_outputs(self):
        m = word_caption.word_caption_compile(timings())
        self.assertEqual(m["sha256"], hashlib.sha256(
            m["vtt"].encode("utf-8")).hexdigest())
        self.assertEqual(m["srt_sha256"], hashlib.sha256(
            m["srt"].encode("utf-8")).hexdigest())

    def test_parse_vtt_recovers_words_and_starts(self):
        m = word_caption.word_caption_compile(timings())
        parsed = word_caption.word_caption_parse_vtt(m["vtt"])
        self.assertEqual([w["word"] for w in parsed["words"]],
                         WORDS)
        self.assertEqual(parsed["words"][1]["start_s"], 0.4)
        self.assertEqual(parsed["words"][6]["start_s"], 2.95)
        self.assertEqual(parsed["parse_errors"], [])
        self.assertEqual(len(parsed["cues"]), 2)

    def test_parse_broken_vtt_records_errors(self):
        parsed = word_caption.word_caption_parse_vtt(
            "no header\n\n00:00:01.000 --> 00:00:02.000\n"
            "كلمة <bogus> أخرى")
        self.assertTrue(any("WEBVTT" in e
                            for e in parsed["parse_errors"]))
        self.assertTrue(any("bogus" in e
                            for e in parsed["parse_errors"]))
        self.assertEqual([w["word"] for w in parsed["words"]],
                         ["كلمة", "أخرى"])

    def test_group_splits_on_gap_and_count(self):
        cues = word_caption.word_caption_group(timings())
        self.assertEqual([len(c["words"]) for c in cues], [6, 4])
        many = [("w%d" % i, i * 0.4, i * 0.4 + 0.35)
                for i in range(13)]
        cues = word_caption.word_caption_group(many)
        self.assertTrue(all(len(c["words"]) <= 6 for c in cues))

    def test_group_splits_on_duration(self):
        slow = [("a", 0.0, 1.4), ("b", 1.5, 2.9),
                ("c", 3.0, 3.4)]
        cues = word_caption.word_caption_group(slow)
        self.assertEqual(len(cues), 2)

    def test_dict_timings_accepted(self):
        dicts = [{"word": w, "start_s": s, "end_s": e}
                 for w, s, e in timings()]
        m = word_caption.word_caption_compile(dicts)
        self.assertEqual(m["word_count"], 10)
        self.assertIs(m["verbatim"], True)

    def test_empty_timings_fail_honestly(self):
        m = word_caption.word_caption_compile([])
        self.assertEqual(m["status"], "failed")
        self.assertEqual(m["word_count"], 0)
        self.assertEqual(m["cue_count"], 0)

    def test_invalid_timings_rejected(self):
        with self.assertRaises(ValueError):
            word_caption.word_caption_compile(
                [("ب", 1.0, 1.3), ("أ", 0.5, 0.8)])
        with self.assertRaises(ValueError):
            word_caption.word_caption_compile([("أ", 0.5, 0.4)])
        with self.assertRaises(ValueError):
            word_caption.word_caption_compile([("", 0.0, 0.3)])
        with self.assertRaises(ValueError):
            word_caption.word_caption_compile(
                [("<b>أ</b>", 0.0, 0.3)])
        with self.assertRaises(ValueError):
            word_caption.word_caption_group(timings(), max_words=0)


class GateTests(unittest.TestCase):
    def test_good_bundle_ready_and_verified(self):
        result = word_caption.word_caption_check(
            word_caption.word_caption_plan(bundle()))
        self.assertTrue(result["ok"])
        self.assertEqual(result["errors"], 0)
        self.assertEqual(result["warnings"], 0)
        self.assertIs(result["word_caption_ready"], True)
        self.assertIs(result["complete"], True)
        self.assertIs(result["word_caption_verified"], True)

    def test_bad_bundle_eight_errors(self):
        bad = bundle(film={"name": ""}, source={"timings": ""},
                     measured={
                         "status": "failed", "word_count": 2,
                         "cue_count": 0, "max_words_per_cue": 2,
                         "max_cue_s": 1.0, "max_cps": 40.0,
                         "min_word_s": 0.3, "max_word_s": 0.4,
                         "max_drift_s": 0.2, "verbatim": False,
                         "vtt": "", "srt": "",
                         "sha256": hashlib.sha256(
                             b"").hexdigest()})
        result = word_caption.word_caption_check(
            word_caption.word_caption_plan(bad))
        self.assertEqual(result["errors"], 8)
        self.assertEqual(result["warnings"], 0)
        self.assertIs(result["word_caption_ready"], False)
        self.assertIs(result["complete"], False)

    def test_fast_reading_warns_and_pulls_readiness(self):
        plan = word_caption.word_caption_plan(
            bundle(words=timings(step=0.27, dur=0.25)))
        self.assertEqual(plan["errors"], 0)
        self.assertEqual(plan["warnings"], 1)
        self.assertEqual(codes(plan),
                         ["word-caption-reading-fast"])
        self.assertTrue(plan["ok"])
        self.assertIs(plan["word_caption_ready"], False)
        self.assertIs(plan["word_caption_verified"], False)

    def test_sha_tamper_blocked(self):
        data = bundle()
        data["measured"] = dict(data["measured"])
        data["measured"]["vtt"] = data["measured"]["vtt"].replace(
            "اللهم", "يا رب")
        plan = word_caption.word_caption_plan(data)
        self.assertEqual(plan["errors"], 1)
        self.assertEqual(codes(plan),
                         ["word-caption-sha-mismatch"])
        self.assertIs(plan["complete"], False)

    def test_word_flash_and_held_blocked(self):
        flash = bundle(words=[("أ", 0.0, 0.05), ("ب", 0.4, 0.75),
                              ("ج", 0.8, 1.15), ("د", 1.2, 1.55)])
        self.assertIn("word-caption-word-flash",
                      codes(word_caption.word_caption_plan(flash)))
        held = bundle(words=[("أ", 0.0, 2.5), ("ب", 2.6, 2.95),
                             ("ج", 3.0, 3.35)])
        self.assertIn("word-caption-word-held",
                      codes(word_caption.word_caption_plan(held)))

    def test_short_word_warns(self):
        data = bundle(words=[("أ", 0.0, 0.10), ("ب", 0.4, 0.75),
                             ("ج", 0.8, 1.15), ("د", 1.2, 1.55)])
        plan = word_caption.word_caption_plan(data)
        self.assertIn("word-caption-word-short", codes(plan))
        self.assertEqual(plan["errors"], 0)

    def test_cue_limits_blocked(self):
        data = bundle()
        data["measured"] = dict(data["measured"],
                                max_words_per_cue=9,
                                max_cue_s=5.0)
        found = codes(word_caption.word_caption_plan(data))
        self.assertIn("word-caption-cue-too-many-words", found)
        self.assertIn("word-caption-cue-too-long", found)

    def test_drift_and_verbatim_blocked(self):
        data = bundle()
        data["measured"] = dict(data["measured"],
                                max_drift_s=0.05, verbatim=False)
        found = codes(word_caption.word_caption_plan(data))
        self.assertIn("word-caption-drift-high", found)
        self.assertIn("word-caption-not-verbatim", found)

    def test_unknown_status_blocked(self):
        data = bundle()
        data["measured"] = dict(data["measured"], status="done")
        plan = word_caption.word_caption_plan(data)
        self.assertIn("word-caption-status-unknown", codes(plan))
        self.assertIs(plan["complete"], False)

    def test_accepted_with_reason_waives(self):
        data = bundle(words=timings(step=0.27, dur=0.25),
                      accepted=[{
                          "code": "word-caption-reading-fast",
                          "reason": "owner keeps the fast pace"}])
        plan = word_caption.word_caption_plan(data)
        self.assertEqual(plan["warnings"], 0)
        self.assertEqual(plan["waived"],
                         ["word-caption-reading-fast"])
        # التحذير الأصلي يسحب verified حتى بعد الإعفاء
        self.assertIs(plan["word_caption_ready"], False)

    def test_accepted_without_reason_or_unknown_code(self):
        fast = timings(step=0.27, dur=0.25)
        plan = word_caption.word_caption_plan(bundle(
            words=fast, accepted=[{
                "code": "word-caption-reading-fast",
                "reason": ""}]))
        self.assertEqual(set(codes(plan)), {
            "word-caption-reading-fast",
            "word-caption-accept-no-reason"})
        plan = word_caption.word_caption_plan(bundle(
            words=fast, accepted=[{
                "code": "word-caption-nope", "reason": "x"}]))
        self.assertIn("word-caption-accept-unknown-code",
                      codes(plan))

    def test_check_rejects_foreign_plan(self):
        with self.assertRaises(ValueError):
            word_caption.word_caption_check({"kind": "other"})
        with self.assertRaises(ValueError):
            word_caption.word_caption_plan("nope")

    def test_report_and_text(self):
        report = word_caption.word_caption_report(
            word_caption.word_caption_plan(bundle()))
        self.assertEqual(report["by_code"], {})
        self.assertIn("word_caption_ready=True", report["text"])
        self.assertIn("SHIPS", report["text"])

    def test_coverage_six_guarantees(self):
        coverage = word_caption.word_caption_coverage()
        self.assertEqual(coverage["total"], 6)
        self.assertEqual(coverage["enforced"], 6)
        self.assertEqual(coverage["guarantees"], [
            "declared", "words", "cues", "timing", "roundtrip",
            "output"])
        self.assertEqual(coverage["pipeline"][-1]["stage"],
                         "render")
        self.assertEqual(coverage["pipeline"][-1]["status"],
                         "new")


class HandlerTests(unittest.TestCase):
    def test_handler_compile_mode_from_words(self):
        result = core.execute("film.word_caption", {
            "film": {"name": "dua-reel-v3"},
            "source": {"timings": "dua-whisper.json"},
            "words": [list(t) for t in timings()]})["result"]
        self.assertEqual(result["mode"], "compile")
        self.assertIs(result["word_caption_ready"], True)
        self.assertIn("<00:00:00.400>", result["vtt"])
        self.assertIn("00:00:00,000", result["srt"])

    def test_handler_declared_mode_from_measured(self):
        result = core.execute("film.word_caption",
                              bundle())["result"]
        self.assertEqual(result["mode"], "declared")
        self.assertIs(result["word_caption_ready"], True)
        self.assertNotIn("vtt", result)

    def test_handler_requires_words_or_measured(self):
        with self.assertRaises(ValueError):
            core.execute("film.word_caption",
                         {"film": {"name": "x"}})

    def test_registered_and_planned(self):
        self.assertEqual(len(core.HANDLERS), 157)
        self.assertIn("film.word_caption", core.HANDLERS)
        plan = core.plan("ترجمة كلمات مؤقتة karaoke")
        ids = [s["id"] for s in plan["steps"]]
        self.assertIn("film.word_caption", ids)


if __name__ == "__main__":
    unittest.main()
