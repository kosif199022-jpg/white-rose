"""اختبارات بوابة film.jais (محوّل ASR العربي).

مقاطع إثبات القلم الحي نفسها (دعاء مشكول EG+MSA
ومقطع لاكلام أخير مسقَط ومدرج)؛ قاموس التقرير
وهاشاته معاد إنتاجها حرفيًا: الجيدة sha ‏f5520b47…
والتحذيرية 367ab740… والسيئة 4 أخطاء بنفس الأكواد
والرسائل والحقائق.
"""
import copy
import hashlib
import json
import unittest

from white_rose import jaisasr

PEN_GOOD_SHA = ("f5520b470df9143955fad5b31c6f99058ccb0c"
                "b5eb93d299dd07a98b510a8c24")
PEN_WARN_SHA = ("367ab740f550cb06861ce29cb12d539d207413"
                "e635c26ad01542ceaa036f331a")
SOURCE = {"engine": "pen-jais-adapter",
          "licence": "Apache-2.0", "wer_percent": 12.4}


def segments(labels=("EG", "MSA")):
    return [
        {"start_s": 0.0, "end_s": 2.8,
         "text": "اللَّهُمَّ اشْرَحْ لِي صَدْرِي",
         "lang": "ar", "dialect": labels[0],
         "no_speech_prob": 0.02,
         "words": [
             {"word": "اللَّهُمَّ", "start_s": 0.0,
              "end_s": 0.8, "prob": 0.96},
             {"word": "اشْرَحْ", "start_s": 0.9,
              "end_s": 1.6, "prob": 0.94},
             {"word": "لِي", "start_s": 1.7,
              "end_s": 2.0, "prob": 0.97},
             {"word": "صَدْرِي", "start_s": 2.1,
              "end_s": 2.8, "prob": 0.95}]},
        {"start_s": 3.0, "end_s": 5.8,
         "text": "وَيَسِّرْ لِي أَمْرِي وَاحْلُلْ عُقْدَةً "
                 "مِنْ لِسَانِي",
         "lang": "ar", "dialect": labels[1],
         "no_speech_prob": 0.03,
         "words": [
             {"word": "وَيَسِّرْ", "start_s": 3.0,
              "end_s": 3.6, "prob": 0.93},
             {"word": "لِي", "start_s": 3.7,
              "end_s": 3.9, "prob": 0.96},
             {"word": "أَمْرِي", "start_s": 4.0,
              "end_s": 4.5, "prob": 0.94},
             {"word": "وَاحْلُلْ", "start_s": 4.6,
              "end_s": 4.9, "prob": 0.92},
             {"word": "عُقْدَةً", "start_s": 4.95,
              "end_s": 5.3, "prob": 0.91},
             {"word": "مِنْ", "start_s": 5.35,
              "end_s": 5.5, "prob": 0.95},
             {"word": "لِسَانِي", "start_s": 5.52,
              "end_s": 5.8, "prob": 0.93}]},
        {"start_s": 6.0, "end_s": 6.6, "text": "",
         "lang": "ar", "dialect": None,
         "no_speech_prob": 0.93},
    ]


def bundle(rendered=None, film=None, source=None,
           segments_in=None, **extra):
    source = SOURCE if source is None else source
    segments_in = segments() if segments_in is None \
        else segments_in
    if rendered is None:
        rendered = jaisasr.jais_asr_compile(
            segments_in, dialect_code="EG",
            diacritize=True, duration_s=7.0, source=source)
    out = {"film": ({"name": "dua-thursday-v1"}
                    if film is None else film),
           "source": source, "segments": segments_in,
           "dialect_code": "EG", "diacritize": True,
           "duration_s": 7.0, "rendered": rendered,
           "status": rendered.get("status"), "accepted": []}
    out.update(extra)
    return out


def codes(report):
    return [f["code"] for f in report["findings"]]


class CompileTests(unittest.TestCase):
    def test_pen_good_facts(self):
        out = jaisasr.jais_asr_compile(
            segments(), dialect_code="EG", diacritize=True,
            duration_s=7.0, source=SOURCE)
        self.assertEqual(out["sha256"], PEN_GOOD_SHA)
        self.assertEqual(out["kept_count"], 2)
        self.assertEqual(out["dropped_count"], 1)
        self.assertEqual(out["word_count"], 11)
        self.assertEqual(out["diacritic_coverage"],
                         0.829268)
        self.assertEqual(out["dialect_mismatch_share"], 0.0)
        self.assertEqual(out["arabic_letters"], 41)
        self.assertEqual(out["diacritic_marks"], 34)
        self.assertEqual(out["no_speech_share"], 0.090909)
        self.assertEqual(out["speech_share"], 0.8)
        self.assertEqual(out["mean_word_prob"], 0.941818)

    def test_dropped_listed_not_swallowed(self):
        out = jaisasr.jais_asr_compile(
            segments(), dialect_code="EG", diacritize=True,
            duration_s=7.0, source=SOURCE)
        dropped = out["dropped_segments"][0]
        self.assertEqual(dropped["index"], 2)
        self.assertFalse(dropped["conflict"])
        self.assertNotIn("6.0", out["transcript"])

    def test_dropped_with_text_is_conflict(self):
        segs = segments()
        segs[2]["text"] = "كلام مهلوس"
        out = jaisasr.jais_asr_compile(
            segs, dialect_code="EG", diacritize=True,
            duration_s=7.0)
        self.assertEqual(out["dropped_conflicts"], 1)
        self.assertTrue(
            out["dropped_segments"][0]["conflict"])

    def test_msa_compatible_with_any_dialect(self):
        out = jaisasr.jais_asr_compile(
            segments(labels=("MSA", "MSA")),
            dialect_code="SA", diacritize=True,
            duration_s=7.0)
        self.assertEqual(out["dialect_mismatch_share"], 0.0)
        out = jaisasr.jais_asr_compile(
            segments(labels=("EG", "SA")),
            dialect_code="EG", diacritize=True,
            duration_s=7.0)
        self.assertEqual(out["dialect_mismatch_share"], 0.5)

    def test_unlabelled_mismatch_none(self):
        segs = segments()
        for seg in segs:
            seg["dialect"] = None
        out = jaisasr.jais_asr_compile(
            segs, dialect_code="EG", duration_s=7.0)
        self.assertIsNone(out["dialect_mismatch_share"])
        self.assertEqual(out["labelled_segments"], 0)

    def test_code_switch_shares(self):
        segs = segments()
        segs[1]["lang"] = "en"
        out = jaisasr.jais_asr_compile(
            segs, dialect_code="EG", duration_s=7.0)
        self.assertEqual(out["code_switches"], 1)
        self.assertEqual(out["non_arabic_share"],
                         round(7 / 11, 6))
        self.assertEqual(out["lang_word_shares"]["ar"],
                         round(4 / 11, 6))

    def test_word_count_from_text_without_words(self):
        segs = segments()
        for seg in segs[:2]:
            seg.pop("words")
        out = jaisasr.jais_asr_compile(
            segs, dialect_code="EG", duration_s=7.0)
        self.assertEqual(out["word_count"], 11)
        self.assertEqual(out["word_timed_share"], 0.0)
        self.assertIsNone(out["mean_word_prob"])

    def test_png_bytes_deterministic(self):
        a = jaisasr.jais_png_bytes(
            segments(), dialect_code="EG", diacritize=True,
            duration_s=7.0)
        b = jaisasr.jais_png_bytes(
            segments(), dialect_code="EG", diacritize=True,
            duration_s=7.0)
        self.assertEqual(a, b)
        self.assertTrue(a.startswith(b"\x89PNG"))

    def test_invalid_segments_refused(self):
        for bad in (None, [], ["x"],
                    [{"start_s": 0, "end_s": 1}],
                    [{"start_s": 1, "end_s": 1,
                      "text": "a"}],
                    [{"start_s": -1, "end_s": 1,
                      "text": "a"}],
                    [{"start_s": 0, "end_s": float("inf"),
                      "text": "a"}]):
            with self.assertRaises(ValueError):
                jaisasr.jais_asr_compile(bad)

    def test_overlap_and_past_audio_refused(self):
        segs = segments()
        segs[1]["start_s"] = 2.0
        with self.assertRaises(ValueError):
            jaisasr.jais_asr_compile(segs, duration_s=7.0)
        with self.assertRaises(ValueError):
            jaisasr.jais_asr_compile(
                segments(), duration_s=6.0)

    def test_invalid_labels_refused(self):
        for mutate in (
                lambda s: s[0].update(lang="de"),
                lambda s: s[0].update(dialect="XX"),
                lambda s: s[0].update(no_speech_prob=2),
                lambda s: s[0].update(text=""),
                lambda s: s[0]["words"][0].update(
                    end_s=9.9),
                lambda s: s[0]["words"][0].update(prob=2)):
            segs = segments()
            mutate(segs)
            with self.assertRaises(ValueError):
                jaisasr.jais_asr_compile(
                    segs, duration_s=7.0)

    def test_invalid_params_refused(self):
        for kwargs in ({"dialect_code": "XX"},
                       {"dialect_code": ""},
                       {"diacritize": "yes"},
                       {"duration_s": 0},
                       {"duration_s": float("nan")}):
            with self.assertRaises(ValueError):
                jaisasr.jais_asr_compile(
                    segments(), **kwargs)

    def test_budgets_refuse_never_truncate(self):
        many = [{"start_s": float(i), "end_s": i + 0.5,
                 "text": "كلمة"} for i in range(501)]
        with self.assertRaises(ValueError):
            jaisasr.jais_asr_compile(many)


class GateTests(unittest.TestCase):
    def test_pen_good_ships(self):
        report = jaisasr.jais_report(
            jaisasr.jais_plan(bundle()))
        self.assertTrue(report["ok"])
        self.assertTrue(report["jais_ready"])
        self.assertTrue(report["jais_verified"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_GOOD_SHA)
        self.assertEqual(
            report["text"],
            "jais: 0 error(s), 0 warning(s), "
            "jais_ready=True — SHIPS")

    def test_pen_warn_wer_and_dialect(self):
        report = jaisasr.jais_report(
            jaisasr.jais_plan(bundle(
                segments_in=segments(labels=("EG", "SA")),
                source={"engine": "pen-jais-adapter",
                        "licence": "Apache-2.0",
                        "wer_percent": 24.0})))
        self.assertTrue(report["ok"])
        self.assertFalse(report["jais_ready"])
        self.assertFalse(report["jais_verified"])
        self.assertEqual(report["warnings"], 2)
        self.assertEqual(codes(report),
                         ["jais-wer-elevated",
                          "jais-dialect-mismatch-many"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_WARN_SHA)

    def test_pen_bad_four_errors(self):
        rendered = copy.deepcopy(
            jaisasr.jais_asr_compile(
                segments(), dialect_code="EG",
                diacritize=True, duration_s=7.0,
                source={"engine": "pen-jais-adapter",
                        "licence": "Apache-2.0",
                        "wer_percent": 38.0}))
        rendered["sha256"] = "0" * 64
        report = jaisasr.jais_report(
            jaisasr.jais_plan(bundle(
                rendered=rendered, film={"name": ""},
                source={"engine": "borrowed asr",
                        "licence": "unknown",
                        "wer_percent": 38.0})))
        self.assertEqual(report["errors"], 4)
        self.assertEqual(codes(report), [
            "jais-film-undeclared",
            "jais-licence-unknown",
            "jais-wer-high",
            "jais-rendered-mismatch"])
        self.assertFalse(report["complete"])
        self.assertFalse(report["jais_ready"])

    def test_undeclared_source_licence_wer(self):
        report = jaisasr.jais_report(
            jaisasr.jais_plan(bundle(source={})))
        self.assertIn("jais-source-undeclared",
                      codes(report))
        self.assertIn("jais-licence-unknown", codes(report))
        self.assertIn("jais-wer-undeclared", codes(report))

    def test_dialect_mismatch_high_is_error(self):
        report = jaisasr.jais_report(
            jaisasr.jais_plan(bundle(
                segments_in=segments(labels=("SA", "KW")))))
        self.assertIn("jais-dialect-mismatch-high",
                      codes(report))
        self.assertFalse(report["ok"])

    def test_diacritize_missing_and_thin(self):
        segs = segments()
        segs[0]["text"] = "اللهم اشرح لي صدري"
        segs[1]["text"] = "ويسر لي أمري واحلل عقدة من لساني"
        report = jaisasr.jais_report(
            jaisasr.jais_plan(bundle(segments_in=segs)))
        self.assertIn("jais-diacritize-missing",
                      codes(report))
        segs[1]["text"] = \
            "وَيَسِّرْ لِي أَمْرِي وَاحْلُلْ عُقْدَةً " \
            "مِنْ لِسَانِي"
        report = jaisasr.jais_report(
            jaisasr.jais_plan(bundle(segments_in=segs)))
        self.assertIn("jais-diacritize-thin", codes(report))

    def test_nospeech_heavy_and_conflict(self):
        segs = segments()
        segs[2]["end_s"] = 6.6
        segs.append({"start_s": 6.6, "end_s": 12.0,
                     "text": "مهلوس", "lang": "ar",
                     "dialect": None,
                     "no_speech_prob": 0.95})
        rendered = jaisasr.jais_asr_compile(
            segs, dialect_code="EG", diacritize=True,
            duration_s=12.0, source=SOURCE)
        report = jaisasr.jais_report(
            jaisasr.jais_plan(bundle(
                rendered=rendered, segments_in=segs,
                duration_s=12.0)))
        self.assertIn("jais-nospeech-heavy", codes(report))
        self.assertIn("jais-nospeech-conflict",
                      codes(report))

    def test_codeswitch_and_word_timing_warnings(self):
        segs = segments()
        segs[1]["lang"] = "en"
        segs[0].pop("words")
        report = jaisasr.jais_report(
            jaisasr.jais_plan(bundle(segments_in=segs)))
        self.assertIn("jais-codeswitch-heavy",
                      codes(report))
        self.assertIn("jais-word-timing-missing",
                      codes(report))

    def test_too_fast_and_fast(self):
        segs = segments()
        segs[0]["end_s"] = 0.5
        segs[0]["words"] = [
            {"word": "اللَّهُمَّ", "start_s": 0.0,
             "end_s": 0.5, "prob": 0.96}]
        segs[1]["start_s"] = 0.6
        report = jaisasr.jais_report(
            jaisasr.jais_plan(bundle(segments_in=segs)))
        self.assertIn("jais-too-fast", codes(report))

    def test_too_few_words(self):
        report = jaisasr.jais_report(
            jaisasr.jais_plan(bundle(
                segments_in=segments()[:1])))
        self.assertIn("jais-too-few-words", codes(report))

    def test_invalid_input_code(self):
        report = jaisasr.jais_report(
            jaisasr.jais_plan(bundle(
                segments_in=[],
                rendered={"status": "completed"})))
        self.assertIn("jais-invalid-input", codes(report))

    def test_measured_mismatch(self):
        rendered = jaisasr.jais_asr_compile(
            segments(), dialect_code="EG", diacritize=True,
            duration_s=7.0, source=SOURCE)
        rendered["word_count"] = 99
        report = jaisasr.jais_report(
            jaisasr.jais_plan(bundle(rendered=rendered)))
        self.assertIn("jais-measured-mismatch",
                      codes(report))

    def test_status_unknown_and_failed(self):
        report = jaisasr.jais_report(
            jaisasr.jais_plan(bundle(status="running")))
        self.assertIn("jais-status-unknown", codes(report))
        report = jaisasr.jais_report(
            jaisasr.jais_plan(bundle(status="failed")))
        self.assertIn("jais-output-failed", codes(report))

    def test_accepted_waiver_keeps_unverified(self):
        report = jaisasr.jais_report(
            jaisasr.jais_plan(bundle(
                segments_in=segments(labels=("EG", "SA")),
                source={"engine": "pen-jais-adapter",
                        "licence": "Apache-2.0",
                        "wer_percent": 24.0},
                accepted=[
                    {"code": "jais-wer-elevated",
                     "reason": "checked against audio"},
                    {"code": "jais-dialect-mismatch-many",
                     "reason": "odd segment reviewed"}])))
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["waived"],
                         ["jais-wer-elevated",
                          "jais-dialect-mismatch-many"])
        self.assertFalse(report["jais_verified"])
        self.assertFalse(report["jais_ready"])

    def test_accepted_needs_reason_and_real_code(self):
        report = jaisasr.jais_report(
            jaisasr.jais_plan(bundle(
                source=dict(SOURCE, wer_percent=24.0),
                accepted=[{"code": "jais-wer-elevated",
                           "reason": ""},
                          {"code": "jais-nope",
                           "reason": "x"}])))
        self.assertIn("jais-accept-no-reason", codes(report))
        self.assertIn("jais-accept-unknown-code",
                      codes(report))

    def test_coverage_six_guarantees(self):
        cov = jaisasr.jais_coverage()
        self.assertEqual(cov["total"], 6)
        self.assertEqual(cov["enforced"], 6)
        self.assertEqual(cov["guarantees"],
                         ["declared", "dialect",
                          "diacritize", "nospeech",
                          "timing", "output"])

    def test_plan_not_dict_and_check_kind(self):
        with self.assertRaises(ValueError):
            jaisasr.jais_plan("nope")
        with self.assertRaises(ValueError):
            jaisasr.jais_check({"kind": "ctc"})


class HandlerTests(unittest.TestCase):
    def test_handler_registered_in_module(self):
        self.assertEqual(jaisasr.CAPABILITY, "film.jais")
        self.assertIn("film.jais", jaisasr.HANDLERS)
        self.assertIn("film.jais", jaisasr.INFO)

    def test_handler_measure_mode(self):
        r = jaisasr.HANDLERS["film.jais"]({
            "film": {"name": "dua-thursday-v1"},
            "source": SOURCE, "segments": segments(),
            "dialect_code": "EG", "diacritize": True,
            "duration_s": 7.0})
        self.assertEqual(r["mode"], "measure")
        self.assertEqual(r["capability"], "film.jais")
        self.assertTrue(r["jais_ready"])
        self.assertEqual(r["rendered"]["sha256"],
                         PEN_GOOD_SHA)

    def test_handler_declared_mode(self):
        r = jaisasr.HANDLERS["film.jais"](bundle())
        self.assertEqual(r["mode"], "declared")
        self.assertNotIn("rendered", r)
        self.assertTrue(r["jais_ready"])

    def test_handler_needs_input(self):
        with self.assertRaises(ValueError):
            jaisasr.HANDLERS["film.jais"]({"film": {}})
        with self.assertRaises(ValueError):
            jaisasr.HANDLERS["film.jais"]("nope")

    def test_demo_file_hash(self):
        with open("examples/jaisasr_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 184)
        body = {k: v for k, v in demo.items()
                if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
            separators=(",", ":")).encode(
                "utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(
            demo["sample_application"]["sha256"],
            PEN_GOOD_SHA)
        self.assertEqual(
            demo["jais_warnings"]["facts"]["sha256"],
            PEN_WARN_SHA)
        self.assertEqual(demo["jais_failure"]["errors"], 4)


if __name__ == "__main__":
    unittest.main()
