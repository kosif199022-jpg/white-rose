"""اختبارات بوابة film.cohere (ASR بتوقيت كلمات أصلي).

كلمات إثبات القلم الحي نفسها (دعاء 12 كلمة، وضع
clean يسقط الحشوة يعني فقط، شبكة 10ms تامة)؛
قاموس التقرير وهاشاته معاد إنتاجها حرفيًا:
الجيدة sha ‏5f3a98eb… والتحذيرية 4b155d0f…
والسيئة 4 أخطاء بنفس الأكواد والرسائل والحقائق.
"""
import copy
import hashlib
import json
import math
import unittest

from white_rose import cohereasr

PEN_GOOD_SHA = ("5f3a98eb3a3a08943ba110ff18cf20aba6ad4798"
                "ea2c9f28576e3b7f3770e36f")
PEN_WARN_SHA = ("4b155d0fdef0ce00a19196b2399d7914ee26890"
                "de2a668460a494db8dbd3d4d3")
SOURCE = {"engine": "pen-cohere-adapter",
          "licence": "Apache-2.0", "wer_percent": 18.0}
CLEAN = "اللهم اشرح لي صدري ويسر لي أمري واحلل عقدة من لساني"


def words():
    texts = ["يعني", "اللهم", "اشرح", "لي", "صدري",
             "ويسر", "لي", "أمري", "واحلل", "عقدة",
             "من", "لساني"]
    return [{"word": w, "start_s": round(i * 0.5, 2),
             "end_s": round(i * 0.5 + 0.4, 2),
             "prob": 0.95}
            for i, w in enumerate(texts)]


def bundle(rendered=None, film=None, source=None,
           words_in=None, **extra):
    source = SOURCE if source is None else source
    words_in = words() if words_in is None else words_in
    kw = {"mode": "clean", "language": "ar",
          "detected_language": "ar",
          "detect_confidence": 0.97,
          "duration_s": 6.5, "runtime": "transformers",
          "clean_text": CLEAN}
    kw.update(extra)
    accepted = kw.pop("accepted", [])
    status = kw.pop("status", None)
    if rendered is None:
        rendered = cohereasr.cohere_asr_compile(
            words_in, source=source, **kw)
    out = {"film": ({"name": "dua-thursday-v1"}
                    if film is None else film),
           "source": source, "words": words_in,
           "rendered": rendered,
           "status": status or rendered.get("status"),
           "accepted": accepted}
    out.update(kw)
    return out


def codes(report):
    return [f["code"] for f in report["findings"]]


def report_of(b):
    return cohereasr.cohere_report(cohereasr.cohere_plan(b))


class CompileTests(unittest.TestCase):
    def test_pen_good_facts(self):
        out = cohereasr.cohere_asr_compile(
            words(), mode="clean", language="ar",
            detected_language="ar", detect_confidence=0.97,
            duration_s=6.5, clean_text=CLEAN, source=SOURCE)
        self.assertEqual(out["sha256"], PEN_GOOD_SHA)
        self.assertEqual(out["word_count"], 12)
        self.assertEqual(out["clean_word_count"], 11)
        self.assertEqual(out["deleted_words"], ["يعني"])
        self.assertEqual(out["inserted_words"], [])
        self.assertEqual(out["replaced"], [])
        self.assertEqual(out["non_filler_deleted"], [])
        self.assertEqual(out["filler_words"], ["يعني"])
        self.assertEqual(out["deletion_share"], 0.083333)
        self.assertEqual(out["off_grid_share"], 0.0)
        self.assertEqual(out["grid_ms"], 10.0)
        self.assertTrue(out["language_agrees"])
        self.assertTrue(out["vtt_verbatim"])
        self.assertEqual(out["cue_count"], 2)
        self.assertIn("يعني", out["vtt"])
        self.assertEqual(out["mean_word_prob"], 0.95)
        self.assertEqual(out["words_per_second"], 2.033898)
        self.assertEqual(out["max_gap_s"], 0.1)
        self.assertFalse(out["short_clip"])

    def test_clean_inserts_surfaced(self):
        out = cohereasr.cohere_asr_compile(
            words(), mode="clean", language="ar",
            duration_s=6.5, clean_text=CLEAN + " آمين")
        self.assertEqual(out["inserted_words"], ["آمين"])

    def test_clean_replaces_block(self):
        report = report_of(bundle(
            clean_text="اللهم اشرح لي قلبي ويسر لي أمري "
                       "واحلل عقدة من لساني"))
        self.assertIn("cohere-clean-invents", codes(report))
        self.assertFalse(report["cohere_ready"])

    def test_verbatim_mode_no_diff(self):
        out = cohereasr.cohere_asr_compile(
            words(), mode="verbatim", language="ar",
            duration_s=6.5)
        self.assertIsNone(out["clean_text"])
        self.assertIsNone(out["clean_word_count"])
        self.assertEqual(out["deleted_words"], [])
        self.assertEqual(out["deletion_share"], 0.0)

    def test_repeats_and_fillers_measured(self):
        ws = [{"word": w, "start_s": i * 0.5,
               "end_s": i * 0.5 + 0.4}
              for i, w in enumerate(
                  ["يعني", "يعني", "اللهم", "اللهم"])]
        out = cohereasr.cohere_asr_compile(
            ws, mode="verbatim", language="ar",
            duration_s=2.5)
        self.assertEqual(out["repeat_count"], 2)
        self.assertEqual(out["filler_words"],
                         ["يعني", "يعني"])
        self.assertIsNone(out["mean_word_prob"])

    def test_vllm_grid(self):
        ws = [{"word": w, "start_s": round(i * 0.48, 2),
               "end_s": round(i * 0.48 + 0.40, 2)}
              for i, w in enumerate(
                  ["اللهم", "اشرح", "لي", "صدري"])]
        out = cohereasr.cohere_asr_compile(
            ws, mode="verbatim", language="ar",
            duration_s=2.5, runtime="vllm")
        self.assertEqual(out["grid_ms"], 80.0)
        self.assertEqual(out["off_grid_share"], 0.0)
        self.assertTrue(out["short_clip"])
        self.assertFalse(out["short_clip_auto"])

    def test_offgrid_measured_not_snapped(self):
        ws = words()
        for w in ws:
            w["start_s"] = round(w["start_s"] + 0.037, 3)
            w["end_s"] = round(w["end_s"] + 0.037, 3)
        out = cohereasr.cohere_asr_compile(
            ws, mode="verbatim", language="ar",
            duration_s=6.5)
        self.assertEqual(out["off_grid_share"], 1.0)
        self.assertGreater(out["max_grid_deviation_ms"], 2.0)
        self.assertEqual(out["words"][0]["start_s"], 0.037)

    def test_invalid_inputs_raise(self):
        bad_calls = [
            (([],), {}),
            ((words(),), {"mode": "polished"}),
            ((words(),), {"mode": "clean"}),
            ((words(),), {"runtime": "onnx"}),
            ((words(),), {"language": "arabic!"}),
            ((words(),), {"detected_language": "x"}),
            ((words(),), {"detect_confidence": 1.5}),
            ((words(),), {"duration_s": 0}),
            ((words(),), {"clean_text": 3}),
        ]
        for args, kw in bad_calls:
            with self.assertRaises(ValueError):
                cohereasr.cohere_asr_compile(*args, **kw)

    def test_word_shape_raises(self):
        ws = words()
        ws[1] = dict(ws[1], start_s=0.1)
        with self.assertRaises(ValueError):
            cohereasr.cohere_asr_compile(ws)
        ws = words()
        ws[0] = dict(ws[0], end_s=0.0)
        with self.assertRaises(ValueError):
            cohereasr.cohere_asr_compile(ws)
        ws = words()
        ws[-1] = dict(ws[-1], end_s=9.0)
        with self.assertRaises(ValueError):
            cohereasr.cohere_asr_compile(
                ws, duration_s=6.5)
        ws = words()
        ws[0] = dict(ws[0], prob=2.0)
        with self.assertRaises(ValueError):
            cohereasr.cohere_asr_compile(ws)
        ws = words()
        ws[0] = {"start_s": 0.0, "end_s": 0.4}
        with self.assertRaises(ValueError):
            cohereasr.cohere_asr_compile(ws)

    def test_nan_inf_rejected_stricter(self):
        for kw in ({"detect_confidence": math.nan},
                   {"duration_s": math.inf}):
            with self.assertRaises(ValueError):
                cohereasr.cohere_asr_compile(words(), **kw)
        ws = words()
        ws[0] = dict(ws[0], start_s=math.nan)
        with self.assertRaises(ValueError):
            cohereasr.cohere_asr_compile(ws)
        ws = words()
        ws[0] = dict(ws[0], prob=math.inf)
        with self.assertRaises(ValueError):
            cohereasr.cohere_asr_compile(ws)

    def test_word_budget_refuses(self):
        ws = [{"word": "كلمة", "start_s": i * 0.5,
               "end_s": i * 0.5 + 0.4}
              for i in range(cohereasr.COHERE_MAX_WORDS + 1)]
        with self.assertRaises(ValueError):
            cohereasr.cohere_asr_compile(ws)

    def test_png_sheet(self):
        png = cohereasr.cohere_png_bytes(
            words(), mode="clean", language="ar",
            detected_language="ar", detect_confidence=0.97,
            duration_s=6.5, clean_text=CLEAN)
        self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")
        self.assertGreater(len(png), 2000)


class GateTests(unittest.TestCase):
    def test_good_ships(self):
        report = report_of(bundle())
        self.assertTrue(report["ok"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)
        self.assertTrue(report["cohere_ready"])
        self.assertTrue(report["cohere_verified"])
        self.assertTrue(report["complete"])
        self.assertEqual(report["by_code"], {})
        self.assertEqual(report["facts"]["sha256"],
                         PEN_GOOD_SHA)
        self.assertIn("SHIPS", report["text"])

    def test_warn_pen_exact(self):
        report = report_of(bundle(
            source=dict(SOURCE, wer_percent=24.0),
            clean_text="اللهم اشرح لي صدري ويسر لي أمري "
                       "واحلل من لساني"))
        self.assertEqual(codes(report), [
            "cohere-wer-elevated",
            "cohere-clean-deletes-many",
            "cohere-clean-deletes-content"])
        self.assertTrue(report["ok"])
        self.assertFalse(report["cohere_ready"])
        self.assertFalse(report["cohere_verified"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_WARN_SHA)
        self.assertEqual(report["facts"]["deletion_share"],
                         0.166667)

    def test_bad_pen_exact(self):
        rendered = copy.deepcopy(
            cohereasr.cohere_asr_compile(
                words(), mode="clean", language="ar",
                detected_language="ar",
                detect_confidence=0.97, duration_s=6.5,
                clean_text=CLEAN,
                source=dict(SOURCE, wer_percent=38.0)))
        rendered["sha256"] = "0" * 64
        report = report_of(bundle(
            rendered=rendered, film={"name": ""},
            source={"engine": "borrowed asr",
                    "licence": "unknown",
                    "wer_percent": 38.0}))
        self.assertEqual(codes(report), [
            "cohere-film-undeclared",
            "cohere-licence-unknown",
            "cohere-wer-high",
            "cohere-rendered-mismatch"])
        self.assertEqual(report["errors"], 4)
        self.assertFalse(report["ok"])
        self.assertIn("BLOCKED", report["text"])

    def test_undeclared_source_and_wer(self):
        report = report_of(bundle(
            source={"licence": "Apache-2.0"}))
        self.assertIn("cohere-source-undeclared",
                      codes(report))
        self.assertIn("cohere-wer-undeclared",
                      codes(report))

    def test_short_clip_auto_blocks(self):
        report = report_of(bundle(
            words_in=words()[:4], mode="verbatim",
            language="auto", detected_language="ar",
            duration_s=2.5, clean_text=None))
        self.assertEqual(set(codes(report)),
                         {"cohere-short-clip-auto"})

    def test_language_mismatch_blocks(self):
        report = report_of(bundle(detected_language="fr"))
        self.assertEqual(set(codes(report)),
                         {"cohere-language-mismatch"})

    def test_detected_undeclared_warns(self):
        report = report_of(bundle(
            language="auto", detected_language=None,
            detect_confidence=None))
        self.assertEqual(set(codes(report)),
                         {"cohere-detected-undeclared"})
        self.assertTrue(report["ok"])
        self.assertFalse(report["cohere_ready"])

    def test_detect_weak_warns(self):
        report = report_of(bundle(detect_confidence=0.5))
        self.assertEqual(set(codes(report)),
                         {"cohere-detect-weak"})

    def test_offgrid_heavy_blocks(self):
        ws = words()
        for w in ws:
            w["start_s"] = round(w["start_s"] + 0.037, 3)
            w["end_s"] = round(w["end_s"] + 0.037, 3)
        report = report_of(bundle(
            words_in=ws, mode="verbatim", clean_text=None))
        self.assertEqual(set(codes(report)),
                         {"cohere-offgrid-heavy"})

    def test_offgrid_some_warns(self):
        ws = words()
        ws[0] = dict(ws[0], start_s=0.037, end_s=0.437)
        report = report_of(bundle(words_in=ws))
        self.assertIn("cohere-offgrid-some", codes(report))

    def test_clean_deletes_heavy_blocks(self):
        report = report_of(bundle(
            clean_text="اللهم اشرح لي صدري"))
        self.assertIn("cohere-clean-deletes-heavy",
                      codes(report))
        self.assertFalse(report["ok"])

    def test_verbatim_with_clean_warns(self):
        report = report_of(bundle(mode="verbatim"))
        self.assertIn("cohere-verbatim-with-clean",
                      codes(report))

    def test_too_few_words_blocks(self):
        report = report_of(bundle(
            words_in=words()[1:3], mode="verbatim",
            clean_text=None, duration_s=6.5))
        self.assertIn("cohere-too-few-words", codes(report))

    def test_invalid_input_finding(self):
        b = bundle()
        b["words"] = []
        report = report_of(b)
        self.assertIn("cohere-invalid-input", codes(report))
        self.assertFalse(report["complete"])

    def test_measured_mismatch(self):
        b = bundle()
        b["rendered"] = dict(b["rendered"],
                             verbatim_text="نص آخر")
        report = report_of(b)
        self.assertEqual(set(codes(report)),
                         {"cohere-measured-mismatch"})

    def test_status_unknown_and_failed(self):
        b = bundle()
        b["status"] = "running"
        self.assertIn("cohere-status-unknown",
                      codes(report_of(b)))
        b = bundle()
        b["status"] = "failed"
        report = report_of(b)
        self.assertEqual(set(codes(report)),
                         {"cohere-output-failed"})

    def test_accepted_waives_but_not_verified(self):
        report = report_of(bundle(
            source=dict(SOURCE, wer_percent=24.0),
            clean_text="اللهم اشرح لي صدري ويسر لي أمري "
                       "واحلل من لساني",
            accepted=[
                {"code": "cohere-wer-elevated",
                 "reason": "checked by ear"},
                {"code": "cohere-clean-deletes-many",
                 "reason": "checked by ear"},
                {"code": "cohere-clean-deletes-content",
                 "reason": "checked by ear"}]))
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(len(report["waived"]), 3)
        self.assertFalse(report["cohere_verified"])
        self.assertFalse(report["cohere_ready"])

    def test_accepted_needs_reason_and_real_code(self):
        report = report_of(bundle(
            source=dict(SOURCE, wer_percent=24.0),
            accepted=[{"code": "cohere-wer-elevated",
                       "reason": ""},
                      {"code": "cohere-nope",
                       "reason": "x"}]))
        self.assertIn("cohere-accept-no-reason",
                      codes(report))
        self.assertIn("cohere-accept-unknown-code",
                      codes(report))

    def test_coverage_six_guarantees(self):
        cov = cohereasr.cohere_coverage()
        self.assertEqual(cov["total"], 6)
        self.assertEqual(cov["enforced"], 6)
        self.assertEqual(cov["guarantees"],
                         ["declared", "mode", "language",
                          "grid", "timing", "output"])
        self.assertEqual(
            [g[0] for g in cohereasr.COHERE_GUARANTEES],
            cov["guarantees"])
        self.assertEqual(cohereasr.COHERE_RUNTIMES,
                         {"transformers": 0.010,
                          "vllm": 0.080})
        self.assertEqual(cohereasr.COHERE_SHORT_CLIP_S, 4.0)

    def test_plan_not_dict_and_check_kind(self):
        with self.assertRaises(ValueError):
            cohereasr.cohere_plan("nope")
        with self.assertRaises(ValueError):
            cohereasr.cohere_check({"kind": "jais"})

    def test_check_rederives_findings(self):
        plan = cohereasr.cohere_plan(bundle())
        plan["findings"] = [{"code": "fake"}]
        result = cohereasr.cohere_check(plan)
        self.assertEqual(result["findings"], [])


class HandlerTests(unittest.TestCase):
    def test_handler_registered_in_module(self):
        self.assertEqual(cohereasr.CAPABILITY, "film.cohere")
        self.assertIn("film.cohere", cohereasr.HANDLERS)
        self.assertIn("film.cohere", cohereasr.INFO)

    def test_handler_measure_mode(self):
        r = cohereasr.HANDLERS["film.cohere"]({
            "film": {"name": "dua-thursday-v1"},
            "source": SOURCE, "words": words(),
            "mode": "clean", "language": "ar",
            "detected_language": "ar",
            "detect_confidence": 0.97,
            "duration_s": 6.5, "clean_text": CLEAN})
        self.assertEqual(r["mode"], "measure")
        self.assertEqual(r["capability"], "film.cohere")
        self.assertTrue(r["cohere_ready"])
        self.assertEqual(r["rendered"]["sha256"],
                         PEN_GOOD_SHA)

    def test_handler_declared_mode(self):
        r = cohereasr.HANDLERS["film.cohere"](bundle())
        self.assertEqual(r["mode"], "declared")
        self.assertNotIn("rendered", r)
        self.assertTrue(r["cohere_ready"])

    def test_handler_needs_input(self):
        with self.assertRaises(ValueError):
            cohereasr.HANDLERS["film.cohere"]({"film": {}})
        with self.assertRaises(ValueError):
            cohereasr.HANDLERS["film.cohere"]("nope")

    def test_demo_file_hash(self):
        with open("examples/cohereasr_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 185)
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
            demo["cohere_warnings"]["facts"]["sha256"],
            PEN_WARN_SHA)
        self.assertEqual(demo["cohere_failure"]["errors"], 4)


if __name__ == "__main__":
    unittest.main()
