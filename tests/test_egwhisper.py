"""اختبارات بوابة film.egwhisper (Whisper مصري).

كلمات إثبات القلم الحي نفسها (دعاء مصري 12 كلمة،
واحلل ساقطة المحاذاة)؛ قاموس التقرير وهاشاته معاد
إنتاجها حرفيًا: الجيدة sha 4523d9a2… والتحذيرية
d98209b0… والسيئة 3 أخطاء بنفس الأكواد والرسائل
والحقائق، وقاموس التفريغ وVTT مطابقان.
"""
import hashlib
import json
import unittest

from white_rose import core, egwhisper

PEN_GOOD_SHA = ("4523d9a2f58c8183de6ba6b495c4bff63ee354"
                "0a3b98614910d2b77029ee5749")
PEN_WARN_SHA = ("d98209b0377ed363343e46c058fe1ce241633f"
                "91a9f2166809c2528c9ea4b8d6")


def words(warn=False):
    out = [
        {"word": "اللهم", "start": 0.0, "end": 0.4},
        {"word": "اشرح", "start": 0.44, "end": 0.84},
        {"word": "لي", "start": 0.88, "end": 1.08},
        {"word": "صدري", "start": 1.12, "end": 1.52},
        {"word": "ويسر", "start": 1.56, "end": 1.96},
        {"word": "أمري", "start": 2.0, "end": 2.4},
        {"word": "واحلل", "start": None, "end": None},
        {"word": "وارزقني", "start": 3.6, "end": 4.0},
        {"word": "من", "start": 4.04, "end": 4.24},
        {"word": "حيث", "start": 4.28, "end": 4.56},
        {"word": "لا", "start": 4.6, "end": 4.8},
        {"word": "أحتسب", "start": 4.84, "end": 5.24},
    ]
    if warn:
        out[0] = dict(out[0], word="ٱللَّهُمَّ")
        out[11] = dict(out[11], word="3مرات")
    return out


def bundle(words_in=None, rendered=None, **over):
    out = {"film": {"name": "dua-eg-whisper"},
           "licence": "Apache-2.0", "wer": 14.0,
           "words": words() if words_in is None
           else words_in,
           "predict_timestamps": True,
           "timestamp_mix_pct": 23.4,
           "group_gap_s": 0.80, "max_cue_s": 7.0,
           "max_cue_chars": 42, "speakers": 1,
           "register": "formal", "purpose": "navigation",
           "status": "completed", "accepted": []}
    out.update(over)
    if rendered is None:
        try:
            rendered = egwhisper.egwhisper_compile(
                out["words"],
                predict_timestamps=out["predict_timestamps"],
                timestamp_mix_pct=out["timestamp_mix_pct"],
                group_gap_s=out["group_gap_s"],
                max_cue_s=out["max_cue_s"],
                max_cue_chars=out["max_cue_chars"],
                speakers=out["speakers"],
                register=out["register"],
                purpose=out["purpose"])
        except ValueError:
            rendered = {"stale": True}
    out["rendered"] = rendered
    return out


def report(**kw):
    return egwhisper.egwhisper_report(
        egwhisper.egwhisper_plan(bundle(**kw)))


def codes(result):
    return {f["code"] for f in result["findings"]}


class EgwhisperCompileTests(unittest.TestCase):
    def test_pen_facts(self):
        r = egwhisper.egwhisper_compile(words())
        self.assertEqual(
            (r["word_count"], r["timed_count"],
             r["dropped_count"], r["cue_count"]),
            (12, 11, 1, 2))
        self.assertEqual(r["dropped_share"], 0.0833)
        self.assertEqual(r["off_grid_share"], 0.0)
        self.assertEqual(r["sha256"], PEN_GOOD_SHA)
        self.assertIs(r["segments_ignored"], True)
        self.assertIs(r["weights_embedded"], False)
        self.assertIs(r["is_forced_alignment"], False)
        self.assertIs(r["navigation_aid_only"], True)

    def test_dropped_word_kept(self):
        r = egwhisper.egwhisper_compile(words())
        self.assertIsNone(r["words"][6]["start_s"])
        self.assertIn("واحلل", r["text"])
        self.assertIn("واحلل", r["cues"][0]["text"])
        self.assertNotIn("واحلل", r["cues"][0]["timed_text"])
        self.assertEqual(r["cues"][0]["end_s"], 2.4)
        drop = r["dropped"][0]
        self.assertEqual(
            (drop["index"], drop["estimated_start_s"],
             drop["estimated_end_s"], drop["estimated"]),
            (6, 2.4, 3.6, True))
        self.assertIn("NOTE dropped", r["vtt"])
        self.assertEqual(r["vtt_cue_count"], 2)
        self.assertEqual(r["vtt_parse_errors"], [])

    def test_routing_and_limits_raise(self):
        with self.assertRaisesRegex(ValueError, "routing"):
            egwhisper.egwhisper_compile(
                words(), predict_timestamps=False)
        with self.assertRaisesRegex(ValueError, "mix"):
            egwhisper.egwhisper_compile(
                words(), timestamp_mix_pct=0)
        with self.assertRaisesRegex(ValueError, "one-speaker"):
            egwhisper.egwhisper_compile(words(), speakers=2)
        with self.assertRaisesRegex(ValueError, "navigation"):
            egwhisper.egwhisper_compile(
                words(), purpose="quran")
        with self.assertRaisesRegex(ValueError, "register"):
            egwhisper.egwhisper_compile(
                words(), register="street")

    def test_bad_words_raise(self):
        half = words()
        half[6] = {"word": "واحلل", "start": 2.4, "end": None}
        with self.assertRaisesRegex(ValueError, "exactly one"):
            egwhisper.egwhisper_compile(half)
        overlap = words()
        overlap[1] = {"word": "اشرح", "start": 0.2,
                      "end": 0.84}
        with self.assertRaisesRegex(ValueError, "overlaps"):
            egwhisper.egwhisper_compile(overlap)
        with self.assertRaisesRegex(ValueError, "at least"):
            egwhisper.egwhisper_compile(words()[:2])
        with self.assertRaisesRegex(ValueError, "over budget"):
            egwhisper.egwhisper_compile(
                [{"word": "ك", "start": i * 0.02,
                  "end": i * 0.02 + 0.02}
                 for i in range(5001)])

    def test_offgrid_measured_not_snapped(self):
        off = words()
        off[0] = {"word": "اللهم", "start": 0.0, "end": 0.41}
        r = egwhisper.egwhisper_compile(off)
        self.assertEqual(r["words"][0]["end_s"], 0.41)
        self.assertEqual(r["off_grid_count"], 1)
        self.assertEqual(r["max_grid_deviation_s"], 0.01)
        self.assertEqual(codes(report(words_in=off)),
                         {"egwhisper-offgrid-warn"})

    def test_orthography_measured(self):
        r = egwhisper.egwhisper_compile(words(warn=True))
        self.assertEqual(r["tashkeel_marks"], 5)
        self.assertEqual(r["digit_tokens"], ["3مرات"])
        self.assertEqual(r["sha256"], PEN_WARN_SHA)

    def test_png_sheet(self):
        png = egwhisper.egwhisper_png_bytes(words())
        self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")


class EgwhisperGateTests(unittest.TestCase):
    def test_good_ships_pen(self):
        result = report()
        self.assertTrue(result["ok"])
        self.assertEqual(result["warnings"], 0)
        self.assertTrue(result["egwhisper_ready"])
        self.assertTrue(result["egwhisper_verified"])
        self.assertEqual(result["facts"]["sha256"],
                         PEN_GOOD_SHA)
        self.assertIn("SHIPS", result["text"])

    def test_bad_pen_exact(self):
        result = report(predict_timestamps=False,
                        licence="GPL-3.0", wer=40.0)
        self.assertEqual(result["errors"], 3)
        self.assertEqual(codes(result), {
            "egwhisper-licence", "egwhisper-wer-high",
            "egwhisper-invalid-input"})
        self.assertEqual(result["facts"], {})
        self.assertFalse(result["egwhisper_ready"])

    def test_warn_pen_exact(self):
        result = report(words_in=words(warn=True), wer=None)
        self.assertTrue(result["ok"])
        self.assertEqual(result["warnings"], 3)
        self.assertEqual(codes(result), {
            "egwhisper-wer-undeclared",
            "egwhisper-tashkeel", "egwhisper-digits"})
        self.assertEqual(result["facts"]["sha256"],
                         PEN_WARN_SHA)

    def test_mix_low_warns(self):
        self.assertEqual(
            codes(report(timestamp_mix_pct=5.0)),
            {"egwhisper-mix-low"})

    def test_dropped_high_blocks(self):
        many = words()
        for i in (1, 3, 8, 10):
            many[i] = dict(many[i], start=None, end=None)
        result = report(words_in=many)
        self.assertIn("egwhisper-dropped-high", codes(result))
        self.assertFalse(result["ok"])

    def test_register_warns(self):
        self.assertEqual(codes(report(register="colloquial")),
                         {"egwhisper-register"})

    def test_licence_and_wer(self):
        self.assertIn("egwhisper-licence",
                      codes(report(licence="MIT")))
        self.assertEqual(codes(report(wer=25.0)),
                         {"egwhisper-wer-warn"})
        self.assertIn("egwhisper-wer-invalid",
                      codes(report(wer="high")))

    def test_film_undeclared(self):
        self.assertIn("egwhisper-film-undeclared",
                      codes(report(film={})))

    def test_rendered_mismatch(self):
        bad = bundle()
        bad["rendered"] = dict(bad["rendered"], cue_count=99)
        result = egwhisper.egwhisper_report(
            egwhisper.egwhisper_plan(bad))
        self.assertEqual(codes(result),
                         {"egwhisper-rendered-mismatch"})

    def test_status_failed_and_unknown(self):
        self.assertEqual(codes(report(status="failed")),
                         {"egwhisper-output-failed"})
        self.assertEqual(codes(report(status="weird")),
                         {"egwhisper-status-unknown"})

    def test_accepted_waives(self):
        result = report(
            wer=None,
            accepted=[{"code": "egwhisper-wer-undeclared",
                       "reason": "checked by ear"}])
        self.assertEqual(result["findings"], [])
        self.assertEqual(result["waived"],
                         ["egwhisper-wer-undeclared"])

    def test_accepted_needs_reason_and_real_code(self):
        result = report(
            wer=None,
            accepted=[{"code": "egwhisper-wer-undeclared"},
                      {"code": "egwhisper-nope",
                       "reason": "x"}])
        self.assertIn("egwhisper-accept-no-reason",
                      codes(result))
        self.assertIn("egwhisper-accept-unknown-code",
                      codes(result))

    def test_coverage_six(self):
        cov = egwhisper.egwhisper_coverage()
        self.assertEqual((cov["total"], cov["enforced"]),
                         (6, 6))
        self.assertEqual(cov["guarantees"], [
            "declared", "routing", "words", "dropped",
            "grouping", "output"])

    def test_plan_not_dict_and_check_kind(self):
        with self.assertRaises(ValueError):
            egwhisper.egwhisper_plan("nope")
        with self.assertRaises(ValueError):
            egwhisper.egwhisper_check({"kind": "metro"})

    def test_check_rederives(self):
        plan = egwhisper.egwhisper_plan(bundle(wer=40.0))
        plan["findings"] = []
        result = egwhisper.egwhisper_check(plan)
        self.assertEqual(result["errors"], 1)


class EgwhisperRegistrationTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.egwhisper", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 268)

    def test_measure_mode(self):
        payload = bundle()
        del payload["rendered"]
        out = core.HANDLERS["film.egwhisper"](payload)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["egwhisper_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_GOOD_SHA)

    def test_declared_mode(self):
        out = core.HANDLERS["film.egwhisper"](bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"], "film.egwhisper")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            core.HANDLERS["film.egwhisper"]({"film": {}})

    def test_demo_file_hash(self):
        with open("examples/egwhisper_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 189)
        body = {k: v for k, v in demo.items()
                if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(
            demo["sample_application"]["sha256"],
            PEN_GOOD_SHA)
        self.assertEqual(
            demo["egwhisper_warnings"]["facts"]["sha256"],
            PEN_WARN_SHA)
        self.assertEqual(demo["egwhisper_failure"]["errors"], 3)


if __name__ == "__main__":
    unittest.main()
