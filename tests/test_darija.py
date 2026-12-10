"""اختبارات بوابة film.darija (توجيه ترجمة تبديل اللغة).

كلمات إثبات القلم الحي نفسها (7 عربية + 2 فرنسية + 1
إنجليزية جيدة، و6 من 8 لاتينية تحذيرية)؛ قاموس التقرير
وهاشاته معاد إنتاجها حرفيًا: الجيدة sha ‏ef3f5031…‎
والتحذيرية ‏3daa26c5…‎ والسيئة 4 أخطاء بنفس الأكواد
والرسائل والحقائق.
"""
import copy
import hashlib
import json
import unittest

from white_rose import darija

PEN_GOOD_SHA = ("ef3f50312d9ef31dfd44fc9b71e4d789c2cddb94c6"
                "fe7112f31e4b4a46700e13")
PEN_WARN_SHA = ("3daa26c587d7820e371bf03558792337ec2af325943"
                "a569f7f46162d89d6925c")
SOURCE = {"engine": "living-pen code-switch router (own code)",
          "licence": "MIT"}
ALIGNERS = {"ar": {"model": "wav2vec2-ar",
                   "licence": "Apache-2.0"},
            "fr": {"model": "wav2vec2-fr",
                   "licence": "Apache-2.0"},
            "en": {"model": "wav2vec2-en",
                   "licence": "MIT"}}


def words(spec=None):
    if spec is None:
        spec = [("اللهم", None), ("اشرح", None), ("لي", None),
                ("صدري", None), ("merci", "fr"),
                ("beaucoup", "fr"), ("ويسر", None),
                ("لي", None), ("أمري", None), ("thanks", "en")]
    out = []
    for i, (text, lang) in enumerate(spec):
        word = {"word": text, "start_s": i * 0.4,
                "end_s": i * 0.4 + 0.32}
        if lang:
            word["lang"] = lang
        out.append(word)
    return out


def warn_words():
    return words([("اللهم", None), ("اشرح", None),
                  ("merci", "fr"), ("beaucoup", "fr"),
                  ("pour", "fr"), ("thank", "en"),
                  ("you", "en"), ("friend", "en")])


def bundle(words_=None, rendered=None, film=None,
           source=None, **extra):
    words_ = words() if words_ is None else words_
    source = SOURCE if source is None else source
    if rendered is None:
        rendered = darija.codeswitch_caption_route(
            words_, ALIGNERS, duration_s=4.2, source=source)
    out = {"film": ({"name": "dua-v1"} if film is None
                    else film),
           "source": source, "words": words_,
           "aligners": ALIGNERS, "duration_s": 4.2,
           "rendered": rendered,
           "status": rendered.get("status"),
           "accepted": []}
    out.update(extra)
    return out


def codes(report):
    return [f["code"] for f in report["findings"]]


class RouteTests(unittest.TestCase):
    def test_pen_good_facts(self):
        route = darija.codeswitch_caption_route(
            words(), ALIGNERS, duration_s=4.2, source=SOURCE)
        self.assertEqual(route["sha256"], PEN_GOOD_SHA)
        self.assertEqual(route["word_count"], 10)
        self.assertEqual(route["language_counts"],
                         {"ar": 7, "fr": 2, "en": 1})
        self.assertEqual(route["language_shares"],
                         {"ar": 0.7, "en": 0.1, "fr": 0.2})
        self.assertEqual(route["switch_count"], 3)
        self.assertEqual(route["latin_share"], 0.3)
        self.assertEqual(route["languages"],
                         ["ar", "en", "fr"])
        self.assertEqual(
            [r["lang"] for r in route["runs"]],
            ["ar", "fr", "ar", "en"])

    def test_pen_warn_facts(self):
        route = darija.codeswitch_caption_route(
            warn_words(), ALIGNERS, duration_s=4.2,
            source=SOURCE)
        self.assertEqual(route["sha256"], PEN_WARN_SHA)
        self.assertEqual(route["latin_share"], 0.75)
        self.assertEqual(route["switch_count"], 2)

    def test_records_routed_and_inferred(self):
        route = darija.codeswitch_caption_route(
            words(), ALIGNERS, duration_s=4.2, source=SOURCE)
        self.assertTrue(route["records"][0]["lang_inferred"])
        self.assertEqual(route["records"][0]["aligner"],
                         "wav2vec2-ar")
        self.assertFalse(route["records"][4]["lang_inferred"])
        self.assertEqual(route["records"][4]["aligner"],
                         "wav2vec2-fr")
        self.assertEqual(route["records"][9]["script"],
                         "latin")

    def test_captions_verbatim_vtt(self):
        route = darija.codeswitch_caption_route(
            words(), ALIGNERS, duration_s=4.2, source=SOURCE)
        self.assertTrue(route["captions_vtt"].startswith(
            "WEBVTT\n"))
        self.assertIn("merci", route["captions_vtt"])
        self.assertIn("اللهم", route["captions_vtt"])
        self.assertEqual(route["caption_word_count"], 10)

    def test_aliases_normalised(self):
        spec = words([("اللهم", "darija"), ("merci", "French"),
                      ("thanks", "eng")])
        route = darija.codeswitch_caption_route(
            spec, {"ar-MA": "wav2vec2-ar", "fra": "wav2vec2-fr",
                   "english": "wav2vec2-en"})
        self.assertEqual(
            [r["lang"] for r in route["records"]],
            ["ar", "fr", "en"])

    def test_digits_need_no_aligner(self):
        spec = words([("اللهم", None), ("2026", None),
                      ("merci", "fr")])
        route = darija.codeswitch_caption_route(
            spec, {"ar": "wav2vec2-ar", "fr": "wav2vec2-fr"})
        self.assertEqual(route["records"][1]["lang"], "num")
        self.assertEqual(route["records"][1]["aligner"],
                         "(digits: no aligner)")

    def test_latin_without_lang_refused(self):
        spec = words([("اللهم", None), ("merci", None),
                      ("اشرح", None)])
        with self.assertRaises(ValueError):
            darija.codeswitch_caption_route(spec, ALIGNERS)

    def test_transliteration_refused(self):
        spec = words([("allahumma", "ar"), ("اشرح", None),
                      ("لي", None)])
        with self.assertRaises(ValueError):
            darija.codeswitch_caption_route(spec, ALIGNERS)

    def test_mixed_script_refused(self):
        spec = words([("اللهم", None), ("merciاللهم", "fr"),
                      ("لي", None)])
        with self.assertRaises(ValueError):
            darija.codeswitch_caption_route(spec, ALIGNERS)

    def test_unknown_language_refused(self):
        spec = words([("اللهم", None), ("hola", "es"),
                      ("لي", None)])
        with self.assertRaises(ValueError):
            darija.codeswitch_caption_route(spec, ALIGNERS)

    def test_misrouted_named_aligner_refused(self):
        spec = words()
        spec[4]["aligner"] = "wav2vec2-en"
        with self.assertRaises(ValueError):
            darija.codeswitch_caption_route(spec, ALIGNERS)

    def test_missing_aligner_refused(self):
        with self.assertRaises(ValueError):
            darija.codeswitch_caption_route(
                words(), {"ar": "wav2vec2-ar"})

    def test_aligner_registry_validated(self):
        with self.assertRaises(ValueError):
            darija.codeswitch_caption_route(words(), {})
        with self.assertRaises(ValueError):
            darija.codeswitch_caption_route(
                words(), {"es": "wav2vec2-es"})
        with self.assertRaises(ValueError):
            darija.codeswitch_caption_route(
                words(), {"ar": {"model": ""}})

    def test_timing_order_and_duration_refused(self):
        spec = words()
        spec[1]["start_s"] = 0.1
        with self.assertRaises(ValueError):
            darija.codeswitch_caption_route(
                spec, ALIGNERS, duration_s=4.2)
        with self.assertRaises(ValueError):
            darija.codeswitch_caption_route(
                words(), ALIGNERS, duration_s=3.0)
        spec = words()
        spec[0]["end_s"] = 0.0
        with self.assertRaises(ValueError):
            darija.codeswitch_caption_route(spec, ALIGNERS)

    def test_word_budgets_refuse_never_truncate(self):
        with self.assertRaises(ValueError):
            darija.codeswitch_caption_route(
                words()[:2], ALIGNERS)
        many = [{"word": "اللهم", "start_s": i * 0.4,
                 "end_s": i * 0.4 + 0.32}
                for i in range(2001)]
        with self.assertRaises(ValueError):
            darija.codeswitch_caption_route(many, ALIGNERS)

    def test_png_bytes_deterministic(self):
        a = darija.darija_png_bytes(words(), ALIGNERS, 4.2)
        b = darija.darija_png_bytes(words(), ALIGNERS, 4.2)
        self.assertEqual(a, b)
        self.assertTrue(a.startswith(b"\x89PNG"))


class GateTests(unittest.TestCase):
    def test_pen_good_ships(self):
        report = darija.darija_report(
            darija.darija_plan(bundle()))
        self.assertTrue(report["ok"])
        self.assertTrue(report["darija_ready"])
        self.assertTrue(report["darija_verified"])
        self.assertTrue(report["complete"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_GOOD_SHA)
        self.assertEqual(
            report["text"],
            "darija: 0 error(s), 0 warning(s), "
            "darija_ready=True — SHIPS")

    def test_pen_warn_latin_heavy(self):
        report = darija.darija_report(
            darija.darija_plan(bundle(words_=warn_words())))
        self.assertTrue(report["ok"])
        self.assertFalse(report["darija_ready"])
        self.assertFalse(report["darija_verified"])
        self.assertEqual(codes(report),
                         ["darija-latin-heavy"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_WARN_SHA)

    def test_pen_bad_four_errors(self):
        rendered = copy.deepcopy(
            darija.codeswitch_caption_route(
                words(), ALIGNERS, duration_s=4.2,
                source=SOURCE))
        rendered["sha256"] = "0" * 64
        rendered["status"] = "failed"
        report = darija.darija_report(
            darija.darija_plan(bundle(
                rendered=rendered, film={"name": ""},
                source={"engine": "borrowed router",
                        "licence": "unknown"})))
        self.assertEqual(report["errors"], 4)
        self.assertEqual(codes(report), [
            "darija-film-undeclared",
            "darija-licence-unknown",
            "darija-rendered-mismatch",
            "darija-output-failed"])
        self.assertFalse(report["complete"])

    def test_undeclared_source_and_licence(self):
        report = darija.darija_report(
            darija.darija_plan(bundle(source={})))
        self.assertIn("darija-source-undeclared",
                      codes(report))
        self.assertIn("darija-licence-unknown",
                      codes(report))

    def test_too_few_words(self):
        report = darija.darija_report(
            darija.darija_plan(bundle(
                words_=words()[:2],
                rendered={"status": "completed"})))
        self.assertIn("darija-too-few-words", codes(report))

    def test_invalid_input_codes(self):
        spec = words()
        spec[4]["aligner"] = "wav2vec2-en"
        report = darija.darija_report(
            darija.darija_plan(bundle(
                words_=spec,
                rendered={"status": "completed"})))
        self.assertIn("darija-misrouted", codes(report))
        spec = words([("allahumma", "ar"), ("اشرح", None),
                      ("لي", None)])
        report = darija.darija_report(
            darija.darija_plan(bundle(
                words_=spec,
                rendered={"status": "completed"})))
        self.assertIn("darija-script-mismatch",
                      codes(report))
        spec = words([("اللهم", None), ("hola", "es"),
                      ("لي", None)])
        report = darija.darija_report(
            darija.darija_plan(bundle(
                words_=spec,
                rendered={"status": "completed"})))
        self.assertIn("darija-language-unknown",
                      codes(report))
        spec = words()
        spec[1]["start_s"] = 0.1
        report = darija.darija_report(
            darija.darija_plan(bundle(
                words_=spec,
                rendered={"status": "completed"})))
        self.assertIn("darija-invalid-input", codes(report))

    def test_measured_mismatch(self):
        rendered = darija.codeswitch_caption_route(
            words(), ALIGNERS, duration_s=4.2, source=SOURCE)
        rendered["latin_share"] = 0.9
        report = darija.darija_report(
            darija.darija_plan(bundle(rendered=rendered)))
        self.assertIn("darija-measured-mismatch",
                      codes(report))

    def test_switch_storm_warning_and_error(self):
        spec = []
        for i in range(8):
            spec.append(("اللهم", None) if i % 2 == 0
                        else ("merci", "fr"))
        report = darija.darija_report(
            darija.darija_plan(bundle(
                words_=words(spec), duration_s=4.2)))
        self.assertIn("darija-switch-storm", codes(report))
        self.assertEqual(report["warnings"], 1)
        spec = [("اللهم", None) if i % 2 == 0
                else ("merci", "fr") for i in range(14)]
        rendered = darija.codeswitch_caption_route(
            words(spec), ALIGNERS, duration_s=9.9,
            source=SOURCE)
        report = darija.darija_report(
            darija.darija_plan(bundle(
                words_=words(spec), rendered=rendered,
                duration_s=9.9)))
        self.assertIn("darija-switch-storm", codes(report))
        self.assertGreaterEqual(report["errors"], 1)

    def test_single_language_warning(self):
        spec = words([("اللهم", None), ("اشرح", None),
                      ("لي", None), ("صدري", None)])
        report = darija.darija_report(
            darija.darija_plan(bundle(words_=spec)))
        self.assertEqual(codes(report),
                         ["darija-single-language"])

    def test_status_unknown(self):
        report = darija.darija_report(
            darija.darija_plan(bundle(status="running")))
        self.assertIn("darija-status-unknown", codes(report))

    def test_accepted_waiver_keeps_unverified(self):
        report = darija.darija_report(
            darija.darija_plan(bundle(
                words_=warn_words(),
                accepted=[{"code": "darija-latin-heavy",
                           "reason": "latin names intended"}])))
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["waived"],
                         ["darija-latin-heavy"])
        self.assertFalse(report["darija_verified"])
        self.assertFalse(report["darija_ready"])

    def test_accepted_needs_reason_and_real_code(self):
        report = darija.darija_report(
            darija.darija_plan(bundle(
                words_=warn_words(),
                accepted=[{"code": "darija-latin-heavy",
                           "reason": ""},
                          {"code": "darija-nope",
                           "reason": "x"}])))
        self.assertIn("darija-accept-no-reason",
                      codes(report))
        self.assertIn("darija-accept-unknown-code",
                      codes(report))

    def test_coverage_six_guarantees(self):
        cov = darija.darija_coverage()
        self.assertEqual(cov["total"], 6)
        self.assertEqual(cov["enforced"], 6)
        self.assertEqual(cov["guarantees"],
                         ["declared", "language", "routing",
                          "script", "captions", "output"])

    def test_plan_not_dict(self):
        with self.assertRaises(ValueError):
            darija.darija_plan("nope")
        with self.assertRaises(ValueError):
            darija.darija_check({"kind": "other"})


class HandlerTests(unittest.TestCase):
    def test_handler_registered(self):
        self.assertIn("film.darija", darija.HANDLERS)
        self.assertIn("film.darija", darija.INFO)
        self.assertEqual(darija.CAPABILITY, "film.darija")

    def test_handler_measure_mode(self):
        r = darija.HANDLERS["film.darija"]({
            "film": {"name": "dua-v1"}, "source": SOURCE,
            "words": words(), "aligners": ALIGNERS,
            "duration_s": 4.2})
        self.assertEqual(r["mode"], "measure")
        self.assertTrue(r["darija_ready"])
        self.assertEqual(r["rendered"]["sha256"],
                         PEN_GOOD_SHA)

    def test_handler_declared_mode(self):
        r = darija.HANDLERS["film.darija"](bundle())
        self.assertEqual(r["mode"], "declared")
        self.assertNotIn("rendered", r)
        self.assertTrue(r["darija_ready"])

    def test_handler_needs_input(self):
        with self.assertRaises(ValueError):
            darija.HANDLERS["film.darija"]({"film": {}})

    def test_demo_file_hash(self):
        with open("examples/darija_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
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


if __name__ == "__main__":
    unittest.main()
