"""اختبارات بوابة film.ctc (فكّ CTC بمرور واحد).

إطارات إثبات القلم الحي نفسها (7 كلمات دعاء من 28
إطارًا × 80ms، مفكّك متفق 100%، WER ‏14.7 معلن)؛
قاموس التقرير وهاشاته معاد إنتاجها حرفيًا: الجيدة
sha ‏1c037cdc… والتحذيرية 7d96ae79… والسيئة 4 أخطاء
بنفس الأكواد والرسائل والحقائق.
"""
import copy
import hashlib
import json
import unittest

from white_rose import ctcdecode

PEN_GOOD_SHA = ("1c037cdcde789f194fbfd0a52bac5f0634ff70b"
                "85da088c68170877bcc7f6ee0")
PEN_WARN_SHA = ("7d96ae799d983616c27dd77fa2c49c358d2e56"
                "629a91ffd291fdea22a92be2cc")
WORDS = ["اللهم", "اشرح", "لي", "صدري", "ويسر", "لي",
         "أمري"]
SOURCE = {"engine": "pen-ctc-head", "licence": "Apache-2.0",
          "wer_percent": 14.7, "fallback_share": 0.0}


def frames(words=None, prob=0.9):
    out = []
    for word in (words or WORDS):
        for _k in range(3):
            out.append({word: prob, "<blank>": 0.05})
        out.append({"<blank>": 0.8, word: 0.1})
    return out


def decoder(words=None):
    return [{"word": w, "prob": 0.95}
            for w in (words or WORDS)]


def bundle(rendered=None, film=None, source=None,
           frames_in=None, decoder_words=None, **extra):
    source = SOURCE if source is None else source
    frames_in = frames() if frames_in is None else frames_in
    decoder_words = decoder() if decoder_words is None \
        else decoder_words
    if rendered is None:
        rendered = ctcdecode.ctc_decode_compile(
            frames_in, decoder_words=decoder_words,
            source=source)
    out = {"film": ({"name": "dua-thursday-v1"}
                    if film is None else film),
           "source": source, "frames": frames_in,
           "frame_seconds": 0.08, "blank": "<blank>",
           "token_kind": "word",
           "decoder_words": decoder_words,
           "rendered": rendered,
           "status": rendered.get("status"), "accepted": []}
    out.update(extra)
    return out


def codes(report):
    return [f["code"] for f in report["findings"]]


class CompileTests(unittest.TestCase):
    def test_pen_good_facts(self):
        out = ctcdecode.ctc_decode_compile(
            frames(), decoder_words=decoder(),
            source=SOURCE)
        self.assertEqual(out["sha256"], PEN_GOOD_SHA)
        self.assertEqual(out["frame_count"], 28)
        self.assertEqual(out["word_count"], 7)
        self.assertEqual(out["blank_share"], 0.25)
        self.assertEqual(out["mean_ctc_score"], 0.9)
        self.assertEqual(out["low_confidence_share"], 0.0)
        self.assertEqual(out["decoder_agreement"], 1.0)
        self.assertEqual(out["mean_entropy"], 0.285652)
        self.assertEqual(out["text"],
                         "اللهم اشرح لي صدري ويسر لي أمري")
        self.assertEqual(out["duration_s"], 2.24)

    def test_word_spans_and_confidences_apart(self):
        out = ctcdecode.ctc_decode_compile(
            frames(), decoder_words=decoder(),
            source=SOURCE)
        first, last = out["words"][0], out["words"][-1]
        self.assertEqual((first["start_s"], first["end_s"]),
                         (0.0, 0.24))
        self.assertEqual((last["start_s"], last["end_s"]),
                         (1.92, 2.16))
        self.assertEqual(first["ctc_score"], 0.9)
        self.assertEqual(first["decoder_prob"], 0.95)
        self.assertFalse(first["low_confidence"])
        self.assertEqual(
            out["emitted_tokens"][0]["min_margin"], 0.85)

    def test_repeat_across_blank_emits_twice(self):
        fr = [{"لي": 0.9}, {"لي": 0.9}, {"<blank>": 0.9},
              {"لي": 0.9}]
        out = ctcdecode.ctc_decode_compile(fr)
        self.assertEqual([w["word"] for w in out["words"]],
                         ["لي", "لي"])
        self.assertEqual(out["blank_frames"], 1)

    def test_consecutive_repeats_collapse(self):
        fr = [{"لي": 0.9}] * 4 + [{"<blank>": 0.9}]
        out = ctcdecode.ctc_decode_compile(fr)
        self.assertEqual(out["word_count"], 1)
        self.assertEqual(
            out["emitted_tokens"][0]["end_frame"], 3)

    def test_subword_grouping(self):
        fr = [{"▁الل": 0.9}, {"<blank>": 0.9},
              {"هم": 0.9}, {"<blank>": 0.9},
              {"▁لي": 0.9}]
        out = ctcdecode.ctc_decode_compile(
            fr, token_kind="subword")
        self.assertEqual([w["word"] for w in out["words"]],
                         ["اللهم", "لي"])
        self.assertEqual(out["words"][0]["token_count"], 2)

    def test_tie_broken_by_token_name(self):
        out = ctcdecode.ctc_decode_compile(
            [{"b": 0.5, "a": 0.5}])
        self.assertEqual(out["words"][0]["word"], "a")

    def test_decoder_disagreement_measured(self):
        dec = decoder()
        dec[0] = {"word": "غيرها", "prob": 0.5}
        out = ctcdecode.ctc_decode_compile(
            frames(), decoder_words=dec)
        self.assertEqual(out["decoder_agreement"],
                         round(6 / 7, 6))
        self.assertEqual(out["words"][0]["decoder_prob"],
                         0.5)

    def test_decoder_strings_and_absent(self):
        out = ctcdecode.ctc_decode_compile(
            frames(), decoder_words=WORDS)
        self.assertEqual(out["decoder_agreement"], 1.0)
        self.assertIsNone(out["words"][0]["decoder_prob"])
        out = ctcdecode.ctc_decode_compile(frames())
        self.assertIsNone(out["decoder_agreement"])
        self.assertEqual(out["decoder_word_count"], 0)

    def test_low_confidence_flagged(self):
        out = ctcdecode.ctc_decode_compile(
            frames(prob=0.4))
        self.assertEqual(out["low_confidence_share"], 1.0)
        self.assertTrue(
            all(w["low_confidence"] for w in out["words"]))

    def test_png_bytes_deterministic(self):
        a = ctcdecode.ctc_png_bytes(
            frames(), decoder_words=decoder())
        b = ctcdecode.ctc_png_bytes(
            frames(), decoder_words=decoder())
        self.assertEqual(a, b)
        self.assertTrue(a.startswith(b"\x89PNG"))

    def test_invalid_frames_refused(self):
        for bad in (None, [], [{}], ["x"], [{1: 0.5}],
                    [{"a": 1.5}], [{"a": True}],
                    [{"a": float("nan")}],
                    [{"a": 0.7, "b": 0.7}]):
            with self.assertRaises(ValueError):
                ctcdecode.ctc_decode_compile(bad)

    def test_invalid_params_refused(self):
        for kwargs in ({"frame_seconds": 0},
                       {"frame_seconds": 2},
                       {"frame_seconds": float("inf")},
                       {"blank": ""}, {"blank": None},
                       {"token_kind": "char"},
                       {"decoder_words": "x"},
                       {"decoder_words": [{"prob": 0.5}]},
                       {"decoder_words": [
                           {"word": "a", "prob": 2}]}):
            with self.assertRaises(ValueError):
                ctcdecode.ctc_decode_compile(
                    frames(), **kwargs)

    def test_budgets_refuse_never_truncate(self):
        with self.assertRaises(ValueError):
            ctcdecode.ctc_decode_compile(
                [{"a": 0.9}] * 7501)
        with self.assertRaises(ValueError):
            ctcdecode.ctc_decode_compile(
                [{("t%d" % i): 0.01 for i in range(65)}])


class GateTests(unittest.TestCase):
    def test_pen_good_ships(self):
        report = ctcdecode.ctc_report(
            ctcdecode.ctc_plan(bundle()))
        self.assertTrue(report["ok"])
        self.assertTrue(report["ctc_ready"])
        self.assertTrue(report["ctc_verified"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_GOOD_SHA)
        self.assertEqual(
            report["text"],
            "ctc: 0 error(s), 0 warning(s), "
            "ctc_ready=True — SHIPS")

    def test_pen_warn_wer_and_fallback(self):
        report = ctcdecode.ctc_report(
            ctcdecode.ctc_plan(bundle(source={
                "engine": "pen-ctc-head",
                "licence": "Apache-2.0",
                "wer_percent": 24.0,
                "fallback_share": 0.10})))
        self.assertTrue(report["ok"])
        self.assertFalse(report["ctc_ready"])
        self.assertFalse(report["ctc_verified"])
        self.assertEqual(report["warnings"], 2)
        self.assertEqual(codes(report),
                         ["ctc-wer-elevated",
                          "ctc-fallback-used"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_WARN_SHA)

    def test_pen_bad_four_errors(self):
        rendered = copy.deepcopy(
            ctcdecode.ctc_decode_compile(
                frames(), decoder_words=decoder(),
                source={"engine": "pen-ctc-head",
                        "licence": "Apache-2.0",
                        "wer_percent": 38.0,
                        "fallback_share": 0.0}))
        rendered["sha256"] = "0" * 64
        report = ctcdecode.ctc_report(
            ctcdecode.ctc_plan(bundle(
                rendered=rendered, film={"name": ""},
                source={"engine": "borrowed ctc",
                        "licence": "unknown",
                        "wer_percent": 38.0,
                        "fallback_share": 0.0})))
        self.assertEqual(report["errors"], 4)
        self.assertEqual(codes(report), [
            "ctc-film-undeclared",
            "ctc-licence-unknown",
            "ctc-wer-high",
            "ctc-rendered-mismatch"])
        self.assertFalse(report["complete"])
        self.assertFalse(report["ctc_ready"])

    def test_undeclared_source_licence_wer(self):
        report = ctcdecode.ctc_report(
            ctcdecode.ctc_plan(bundle(source={})))
        self.assertIn("ctc-source-undeclared",
                      codes(report))
        self.assertIn("ctc-licence-unknown", codes(report))
        self.assertIn("ctc-wer-undeclared", codes(report))

    def test_fallback_high_is_error(self):
        report = ctcdecode.ctc_report(
            ctcdecode.ctc_plan(bundle(source=dict(
                SOURCE, fallback_share=0.5))))
        self.assertIn("ctc-fallback-high", codes(report))
        self.assertFalse(report["ok"])

    def test_too_few_words(self):
        report = ctcdecode.ctc_report(
            ctcdecode.ctc_plan(bundle(
                frames_in=frames(words=WORDS[:2]),
                decoder_words=decoder(words=WORDS[:2]))))
        self.assertIn("ctc-too-few-words", codes(report))

    def test_invalid_input_code(self):
        report = ctcdecode.ctc_report(
            ctcdecode.ctc_plan(bundle(
                frames_in=[],
                rendered={"status": "completed"})))
        self.assertIn("ctc-invalid-input", codes(report))

    def test_low_confidence_high_and_many(self):
        report = ctcdecode.ctc_report(
            ctcdecode.ctc_plan(bundle(
                frames_in=frames(prob=0.4))))
        self.assertIn("ctc-low-confidence-high",
                      codes(report))
        mixed = frames()
        for i in (0, 1, 2, 4, 5, 6):
            mixed[i] = {WORDS[i // 4]: 0.4,
                        "<blank>": 0.05}
        report = ctcdecode.ctc_report(
            ctcdecode.ctc_plan(bundle(frames_in=mixed)))
        self.assertIn("ctc-low-confidence-many",
                      codes(report))

    def test_blank_heavy_warning(self):
        fr = frames() + [{"<blank>": 0.9}] * 200
        report = ctcdecode.ctc_report(
            ctcdecode.ctc_plan(bundle(frames_in=fr)))
        self.assertIn("ctc-blank-heavy", codes(report))

    def test_decoder_disagrees_error(self):
        dec = [{"word": "x", "prob": 0.9}] * 7
        report = ctcdecode.ctc_report(
            ctcdecode.ctc_plan(bundle(decoder_words=dec)))
        self.assertIn("ctc-decoder-disagrees",
                      codes(report))
        self.assertFalse(report["ok"])

    def test_measured_mismatch(self):
        rendered = ctcdecode.ctc_decode_compile(
            frames(), decoder_words=decoder(),
            source=SOURCE)
        rendered["blank_share"] = 0.99
        report = ctcdecode.ctc_report(
            ctcdecode.ctc_plan(bundle(rendered=rendered)))
        self.assertIn("ctc-measured-mismatch",
                      codes(report))

    def test_status_unknown_and_failed(self):
        report = ctcdecode.ctc_report(
            ctcdecode.ctc_plan(bundle(status="running")))
        self.assertIn("ctc-status-unknown", codes(report))
        report = ctcdecode.ctc_report(
            ctcdecode.ctc_plan(bundle(status="failed")))
        self.assertIn("ctc-output-failed", codes(report))

    def test_accepted_waiver_keeps_unverified(self):
        warn_source = {"engine": "pen-ctc-head",
                       "licence": "Apache-2.0",
                       "wer_percent": 24.0,
                       "fallback_share": 0.10}
        report = ctcdecode.ctc_report(
            ctcdecode.ctc_plan(bundle(
                source=warn_source,
                accepted=[
                    {"code": "ctc-wer-elevated",
                     "reason": "checked against audio"},
                    {"code": "ctc-fallback-used",
                     "reason": "estimated words marked"}])))
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["waived"],
                         ["ctc-wer-elevated",
                          "ctc-fallback-used"])
        self.assertFalse(report["ctc_verified"])
        self.assertFalse(report["ctc_ready"])

    def test_accepted_needs_reason_and_real_code(self):
        report = ctcdecode.ctc_report(
            ctcdecode.ctc_plan(bundle(
                source=dict(SOURCE, wer_percent=24.0),
                accepted=[{"code": "ctc-wer-elevated",
                           "reason": ""},
                          {"code": "ctc-nope",
                           "reason": "x"}])))
        self.assertIn("ctc-accept-no-reason", codes(report))
        self.assertIn("ctc-accept-unknown-code",
                      codes(report))

    def test_coverage_six_guarantees(self):
        cov = ctcdecode.ctc_coverage()
        self.assertEqual(cov["total"], 6)
        self.assertEqual(cov["enforced"], 6)
        self.assertEqual(cov["guarantees"],
                         ["declared", "decode", "timing",
                          "confidence", "honesty", "output"])

    def test_plan_not_dict_and_check_kind(self):
        with self.assertRaises(ValueError):
            ctcdecode.ctc_plan("nope")
        with self.assertRaises(ValueError):
            ctcdecode.ctc_check({"kind": "g2p"})


class HandlerTests(unittest.TestCase):
    def test_handler_registered_in_module(self):
        self.assertEqual(ctcdecode.CAPABILITY, "film.ctc")
        self.assertIn("film.ctc", ctcdecode.HANDLERS)
        self.assertIn("film.ctc", ctcdecode.INFO)

    def test_handler_measure_mode(self):
        r = ctcdecode.HANDLERS["film.ctc"]({
            "film": {"name": "dua-thursday-v1"},
            "source": SOURCE, "frames": frames(),
            "decoder_words": decoder()})
        self.assertEqual(r["mode"], "measure")
        self.assertEqual(r["capability"], "film.ctc")
        self.assertTrue(r["ctc_ready"])
        self.assertEqual(r["rendered"]["sha256"],
                         PEN_GOOD_SHA)

    def test_handler_declared_mode(self):
        r = ctcdecode.HANDLERS["film.ctc"](bundle())
        self.assertEqual(r["mode"], "declared")
        self.assertNotIn("rendered", r)
        self.assertTrue(r["ctc_ready"])

    def test_handler_needs_input(self):
        with self.assertRaises(ValueError):
            ctcdecode.HANDLERS["film.ctc"]({"film": {}})
        with self.assertRaises(ValueError):
            ctcdecode.HANDLERS["film.ctc"]("nope")

    def test_demo_file_hash(self):
        with open("examples/ctcdecode_demo.json",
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
            demo["ctc_warnings"]["facts"]["sha256"],
            PEN_WARN_SHA)
        self.assertEqual(demo["ctc_failure"]["errors"], 4)


if __name__ == "__main__":
    unittest.main()
