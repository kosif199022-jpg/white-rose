"""اختبارات بوابة جودة الترجمة film.caption_qa (دلتا القلم 022c294)."""

import unittest

from white_rose import caption_qa, core

GOOD_SRT = """1
00:00:00,500 --> 00:00:03,000
اللهم ارزقنا قلبا مطمئنا

2
00:00:03,500 --> 00:00:06,000
ونفسا راضية بقضائك
"""
GOOD_TRANSCRIPT = "اللهم ارزقنا قلبا مطمئنا ونفسا راضية بقضائك"


def bundle(**over):
    base = {
        "film": {"name": "dua-reel", "duration_s": 9.0},
        "source": {"format": "srt", "path": "captions/dua.srt"},
        "transcript": GOOD_TRANSCRIPT,
        "measured": caption_qa.caption_qa_parse(GOOD_SRT),
    }
    base.update(over)
    return base


def codes(plan):
    return [f["code"] for f in plan["findings"]]


class ParseTests(unittest.TestCase):
    def test_parse_srt(self):
        m = caption_qa.caption_qa_parse(GOOD_SRT)
        self.assertEqual(m["status"], "completed")
        self.assertEqual(m["format"], "srt")
        self.assertEqual(m["parse_errors"], [])
        self.assertEqual(len(m["cues"]), 2)
        self.assertEqual(m["cues"][0]["start"], 0.5)
        self.assertEqual(m["cues"][1]["end"], 6.0)
        self.assertEqual(m["cues"][0]["lines"],
                         ["اللهم ارزقنا قلبا مطمئنا"])

    def test_parse_vtt_with_note_and_settings(self):
        vtt = ("WEBVTT\n\nNOTE تعليق\nسطر ثان\n\n"
               "intro\n00:00.500 --> 00:03.000 align:center\n"
               "اللهم ارزقنا قلبا مطمئنا\n\n"
               "00:03.500 --> 00:06.000\nونفسا راضية بقضائك\n")
        m = caption_qa.caption_qa_parse(vtt)
        self.assertEqual(m["format"], "vtt")
        self.assertEqual(m["parse_errors"], [])
        self.assertEqual([c["id"] for c in m["cues"]], ["intro", "2"])

    def test_parse_records_garbage_and_bad_timing(self):
        m = caption_qa.caption_qa_parse(
            "garbage block\n\n1\nnot-a-time --> later\nنص\n")
        self.assertEqual(m["cues"], [])
        self.assertEqual(len(m["parse_errors"]), 2)

    def test_parse_format_mismatch_is_error(self):
        m = caption_qa.caption_qa_parse(GOOD_SRT, fmt="vtt")
        self.assertTrue(any("declared vtt" in e
                            for e in m["parse_errors"]))

    def test_parse_unknown_format_falls_back(self):
        m = caption_qa.caption_qa_parse(GOOD_SRT, fmt="ass")
        self.assertEqual(m["format"], "srt")
        self.assertTrue(m["parse_errors"])


class GateTests(unittest.TestCase):
    def test_good_bundle_ready(self):
        plan = caption_qa.caption_qa_plan(bundle())
        self.assertTrue(plan["ok"])
        self.assertTrue(plan["complete"])
        self.assertTrue(plan["caption_qa_verified"])
        self.assertTrue(plan["caption_qa_ready"])
        self.assertEqual(plan["facts"]["cue_count"], 2)
        check = caption_qa.caption_qa_check(plan)
        self.assertTrue(check["caption_qa_ready"])
        self.assertEqual(check["coverage"]["enforced"], 6)

    def test_undeclared_film_and_source_block(self):
        plan = caption_qa.caption_qa_plan(
            bundle(film={}, source={}))
        self.assertIn("caption-qa-film-undeclared", codes(plan))
        self.assertIn("caption-qa-source-undeclared", codes(plan))
        self.assertFalse(plan["complete"])
        self.assertFalse(plan["caption_qa_ready"])

    def test_format_mismatch(self):
        plan = caption_qa.caption_qa_plan(bundle(
            source={"format": "vtt", "path": "captions/dua.vtt"}))
        self.assertIn("caption-qa-format-mismatch", codes(plan))

    def test_no_cues_no_transcript(self):
        plan = caption_qa.caption_qa_plan(bundle(
            transcript="",
            measured={"status": "completed", "format": "srt",
                      "cues": [], "parse_errors": []}))
        self.assertIn("caption-qa-no-cues", codes(plan))
        self.assertIn("caption-qa-no-transcript", codes(plan))
        self.assertFalse(plan["complete"])

    def test_timing_violations(self):
        srt = ("1\n00:00:00,000 --> 00:00:00,400\n"
               + "ك" * 50 + "\n\n"
               "2\n00:00:00,300 --> 00:00:12,000\n"
               "سطر أول\nسطر ثان\nسطر ثالث\n")
        plan = caption_qa.caption_qa_plan(bundle(
            transcript="نص مختلف تماما",
            measured=caption_qa.caption_qa_parse(srt)))
        found = set(codes(plan))
        for code in ("caption-qa-cue-too-short",
                     "caption-qa-reading-too-fast",
                     "caption-qa-line-too-long",
                     "caption-qa-cue-overlap",
                     "caption-qa-past-film-end",
                     "caption-qa-cue-too-long",
                     "caption-qa-too-many-lines",
                     "caption-qa-not-verbatim"):
            self.assertIn(code, found)
        self.assertFalse(plan["ok"])

    def test_inverted_and_unordered(self):
        measured = {"status": "completed", "format": "srt",
                    "parse_errors": [], "cues": [
                        {"id": "1", "start": 5.0, "end": 4.0,
                         "lines": ["أ"], "text": "أ"},
                        {"id": "2", "start": 2.0, "end": 4.0,
                         "lines": ["ب"], "text": "ب"}]}
        plan = caption_qa.caption_qa_plan(bundle(
            transcript="أ ب", measured=measured))
        self.assertIn("caption-qa-cue-inverted", codes(plan))
        self.assertIn("caption-qa-cue-unordered", codes(plan))

    def test_warnings_pull_verified(self):
        # 19.2 حرف/ثانية تحذير قراءة، وفجوة 0.04 تومض.
        srt = ("1\n00:00:00,000 --> 00:00:02,500\n"
               + "ك" * 24 + "\n" + "ك" * 24 + "\n\n"
               "2\n00:00:02,540 --> 00:00:05,000\nتم\n")
        transcript = "ك" * 24 + " " + "ك" * 24 + " تم"
        plan = caption_qa.caption_qa_plan(bundle(
            transcript=transcript,
            measured=caption_qa.caption_qa_parse(srt)))
        self.assertEqual(plan["errors"], 0)
        self.assertTrue(plan["ok"])
        self.assertEqual(plan["warnings"], 2)
        self.assertFalse(plan["caption_qa_verified"])
        self.assertFalse(plan["caption_qa_ready"])

    def test_presentation_forms_rejected(self):
        srt = "1\n00:00:00,500 --> 00:00:03,000\nﷲ أكبر\n"
        plan = caption_qa.caption_qa_plan(bundle(
            transcript="ﷲ أكبر",
            measured=caption_qa.caption_qa_parse(srt)))
        self.assertIn("caption-qa-presentation-forms", codes(plan))

    def test_parse_errors_and_failed_status(self):
        measured = caption_qa.caption_qa_parse("garbage\n")
        measured["status"] = "failed"
        plan = caption_qa.caption_qa_plan(bundle(measured=measured))
        self.assertIn("caption-qa-parse-errors", codes(plan))
        self.assertIn("caption-qa-output-failed", codes(plan))

    def test_unknown_status_incomplete(self):
        measured = caption_qa.caption_qa_parse(GOOD_SRT)
        measured["status"] = "running"
        plan = caption_qa.caption_qa_plan(bundle(measured=measured))
        self.assertIn("caption-qa-status-unknown", codes(plan))
        self.assertFalse(plan["complete"])

    def test_accepted_waiver_needs_code_and_reason(self):
        srt = ("1\n00:00:00,000 --> 00:00:02,500\n"
               + "ك" * 24 + "\n" + "ك" * 24 + "\n")
        base = bundle(transcript="ك" * 24 + " " + "ك" * 24,
                      measured=caption_qa.caption_qa_parse(srt))
        waived = caption_qa.caption_qa_plan(dict(base, accepted=[
            {"code": "caption-qa-reading-fast",
             "reason": "كلمة واحدة ممدودة عمدًا"}]))
        self.assertEqual(waived["warnings"], 0)
        self.assertEqual(waived["waived"],
                         ["caption-qa-reading-fast"])
        # الإعفاء يزيل الملاحظة لا القياس: verified تبقى مسحوبة.
        self.assertFalse(waived["caption_qa_ready"])
        no_reason = caption_qa.caption_qa_plan(dict(base, accepted=[
            {"code": "caption-qa-reading-fast", "reason": ""}]))
        self.assertIn("caption-qa-accept-no-reason", codes(no_reason))
        unknown = caption_qa.caption_qa_plan(dict(base, accepted=[
            {"code": "caption-qa-nope", "reason": "سبب"}]))
        self.assertIn("caption-qa-accept-unknown-code", codes(unknown))

    def test_boundary_cps_and_duration(self):
        # بالضبط 20 حرف/ثانية و0.6 ثانية: لا خطأ (العتبة > لا >=).
        srt = "1\n00:00:00,000 --> 00:00:00,600\n" + "ك" * 12 + "\n"
        plan = caption_qa.caption_qa_plan(bundle(
            transcript="ك" * 12,
            measured=caption_qa.caption_qa_parse(srt)))
        self.assertNotIn("caption-qa-reading-too-fast", codes(plan))
        self.assertNotIn("caption-qa-cue-too-short", codes(plan))
        self.assertIn("caption-qa-cue-short", codes(plan))

    def test_check_rejects_foreign_plan(self):
        with self.assertRaises(ValueError):
            caption_qa.caption_qa_check({"kind": "font_qa"})
        with self.assertRaises(ValueError):
            caption_qa.caption_qa_plan("not-a-dict")

    def test_report_and_text(self):
        report = caption_qa.caption_qa_report(
            caption_qa.caption_qa_plan(bundle()))
        self.assertEqual(report["by_code"], {})
        self.assertIn("SHIPS", report["text"])
        bad = caption_qa.caption_qa_report(
            caption_qa.caption_qa_plan(bundle(film={}, source={})))
        self.assertIn("BLOCKED", bad["text"])
        self.assertEqual(
            bad["by_code"]["caption-qa-film-undeclared"], 1)

    def test_coverage_honest(self):
        cov = caption_qa.caption_qa_coverage()
        self.assertEqual(cov["total"], 6)
        self.assertEqual(cov["enforced"], 6)
        stages = {p["stage"]: p["status"] for p in cov["pipeline"]}
        self.assertEqual(stages["parse"], "covered")
        self.assertEqual(stages["render"], "new")


class HandlerTests(unittest.TestCase):
    def test_handler_parses_inline_text(self):
        result = core.execute("film.caption_qa", {
            "film": {"name": "dua-reel", "duration_s": 9.0},
            "transcript": GOOD_TRANSCRIPT,
            "caption_text": GOOD_SRT})["result"]
        self.assertEqual(result["capability"], "film.caption_qa")
        self.assertEqual(result["mode"], "parse")
        self.assertTrue(result["caption_qa_ready"])

    def test_handler_declared_measured(self):
        result = core.execute("film.caption_qa", bundle())["result"]
        self.assertEqual(result["mode"], "declared")
        self.assertTrue(result["ok"])

    def test_handler_requires_caption_input(self):
        with self.assertRaises(ValueError):
            core.execute("film.caption_qa",
                         {"transcript": GOOD_TRANSCRIPT})

    def test_registered_once(self):
        ids = [c["id"] for c in core.capabilities()]
        self.assertEqual(ids.count("film.caption_qa"), 1)
        self.assertEqual(len(core.HANDLERS), 280)


if __name__ == "__main__":
    unittest.main()
