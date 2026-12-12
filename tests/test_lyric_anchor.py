"""اختبارات بوابة مرساة الكلمات film.lyric_anchor
(دلتا القلم بعد e9e2f35 حتى 4712709)."""

import hashlib
import json
import unittest

from white_rose import core, lyric_anchor


def known():
    return ("اللهم اني اسالك العفو والعافية في الدنيا "
            "والاخرة يا رب").split()


def asr_good(words=None):
    words = words or known()
    asr = [{"word": w, "start_s": 0.5 + i * 0.45,
            "end_s": 0.85 + i * 0.45}
           for i, w in enumerate(words)]
    asr[3] = dict(asr[3], word="العفوو")   # ASR يمدّ كلمة
    asr[5] = dict(asr[5], word="شيء")     # ويسمع كلمة خطأ
    del asr[6]                             # ويُسقط كلمة
    return asr


def bundle(measured=None, **over):
    words = known()
    base = {"film": {"name": "dua-reel-v3"},
            "source": {"words": words, "audio": "dua-voice.wav"},
            "measured": measured if measured is not None
            else lyric_anchor.lyric_anchor_align(
                words, asr_good(), duration_s=6.0)}
    base.update(over)
    return base


def codes(plan):
    return [f["code"] for f in plan["findings"]]


class AlignTests(unittest.TestCase):
    def test_anchors_and_interpolates(self):
        m = bundle()["measured"]
        self.assertEqual(m["status"], "completed")
        self.assertEqual(m["anchored_count"], 8)
        self.assertEqual(m["anchor_ratio"], 0.8)
        self.assertEqual(m["interpolated_count"], 2)
        self.assertEqual(m["max_unanchored_run"], 2)
        self.assertEqual([t["word"] for t in m["timings"]],
                         known())
        interp = [t for t in m["timings"]
                  if t["source"] == "interpolated"]
        self.assertEqual([t["word"] for t in interp],
                         ["في", "الدنيا"])
        self.assertEqual(interp[0]["start_s"], 2.65)
        self.assertEqual(interp[-1]["end_s"], 3.65)
        self.assertIsNone(interp[0]["asr_word"])
        self.assertIsNone(interp[0]["sim"])

    def test_anchor_keeps_asr_timing_and_sim(self):
        m = bundle()["measured"]
        stretched = m["timings"][3]
        self.assertEqual(stretched["word"], "العفو")
        self.assertEqual(stretched["asr_word"], "العفوو")
        self.assertEqual(stretched["source"], "anchor")
        self.assertAlmostEqual(stretched["sim"], 0.833, places=3)
        self.assertEqual((stretched["start_s"],
                          stretched["end_s"]), (1.85, 2.2))
        self.assertAlmostEqual(m["mean_anchor_sim"], 0.9792,
                               places=4)

    def test_arabic_folding_matches_but_ships_verbatim(self):
        words = ["أَسْأَلُكَ", "العفو", "والعافية"]
        asr = [("اسالك", 0.0, 0.4), ("العفو", 0.5, 0.9),
               ("والعافيه", 1.0, 1.5)]
        m = lyric_anchor.lyric_anchor_align(
            words, asr, duration_s=2.0)
        self.assertEqual(m["anchored_count"], 3)
        self.assertEqual([t["word"] for t in m["timings"]], words)

    def test_known_as_string(self):
        m = lyric_anchor.lyric_anchor_align(
            "يا رب العالمين",
            [("يا", 0.0, 0.3), ("رب", 0.4, 0.7),
             ("العالمين", 0.8, 1.4)], duration_s=2.0)
        self.assertEqual(m["anchored_count"], 3)
        self.assertEqual(m["word_count"], 3)

    def test_edge_extrapolation_clamped(self):
        words = ["في", "الدنيا", "يا", "رب", "العالمين"]
        asr = [{"word": w, "start_s": 2.0 + i * 0.5,
                "end_s": 2.4 + i * 0.5}
               for i, w in enumerate(words[2:])]
        m = lyric_anchor.lyric_anchor_align(
            words, asr, duration_s=4.0)
        self.assertEqual(m["anchored_count"], 3)
        head = m["timings"][:2]
        self.assertEqual([t["source"] for t in head],
                         ["extrapolated", "extrapolated"])
        self.assertGreaterEqual(head[0]["start_s"], 0.0)
        self.assertEqual(head[-1]["end_s"], 2.0)
        tail_words = words + ["أجمعين"]
        m2 = lyric_anchor.lyric_anchor_align(
            tail_words, asr, duration_s=3.6)
        self.assertEqual(m2["timings"][-1]["source"],
                         "extrapolated")
        self.assertLessEqual(m2["timings"][-1]["end_s"], 3.6)

    def test_sha_pins_timing_list(self):
        m = bundle()["measured"]
        canonical = json.dumps(m["timings"], sort_keys=True,
                               separators=(",", ":"),
                               ensure_ascii=False)
        self.assertEqual(m["sha256"], hashlib.sha256(
            canonical.encode("utf-8")).hexdigest())

    def test_deterministic(self):
        self.assertEqual(bundle()["measured"],
                         bundle()["measured"])

    def test_empty_and_unmatchable_failed(self):
        self.assertEqual(
            lyric_anchor.lyric_anchor_align([], [])["status"],
            "failed")
        m = lyric_anchor.lyric_anchor_align(
            known(), [("همهمة", 0.0, 0.4)])
        self.assertEqual(m["status"], "failed")
        self.assertEqual(m["timings"], [])
        self.assertEqual(m["max_unanchored_run"], 10)

    def test_bad_asr_rejected(self):
        with self.assertRaises(ValueError):
            lyric_anchor.lyric_anchor_align(
                known(), [{"word": "يا", "start_s": "x",
                           "end_s": 1.0}])
        with self.assertRaises(ValueError):
            lyric_anchor.lyric_anchor_align(
                known(), [("يا",)], duration_s=2.0)
        with self.assertRaises(ValueError):
            lyric_anchor.lyric_anchor_align(
                known(), asr_good(), duration_s=float("nan"))


class GateTests(unittest.TestCase):
    def test_good_bundle_ready(self):
        plan = lyric_anchor.lyric_anchor_plan(bundle())
        self.assertEqual(plan["errors"], 0)
        self.assertEqual(plan["warnings"], 0)
        self.assertIs(plan["lyric_anchor_ready"], True)
        self.assertIs(plan["lyric_anchor_verified"], True)
        self.assertEqual(plan["facts"]["anchored_count"], 8)

    def test_undeclared_film_audio_source(self):
        plan = lyric_anchor.lyric_anchor_plan(bundle(
            film={"name": ""},
            source={"words": [], "audio": ""}))
        self.assertIn("lyric-anchor-film-undeclared", codes(plan))
        self.assertIn("lyric-anchor-audio-undeclared",
                      codes(plan))
        self.assertIn("lyric-anchor-source-undeclared",
                      codes(plan))
        self.assertIs(plan["complete"], False)
        self.assertIs(plan["lyric_anchor_ready"], False)

    def test_synthetic_failure_eight_errors(self):
        measured = {
            "status": "failed", "word_count": 10,
            "anchored_count": 1, "anchor_ratio": 0.1,
            "interpolated_count": 9, "max_unanchored_run": 6,
            "mean_anchor_sim": 0.4, "duration_s": 6.0,
            "timings": [{"word": "شيء", "start_s": 2.0,
                         "end_s": 1.0, "source": "anchor",
                         "asr_word": "شيء", "sim": 0.4}],
            "sha256": "0" * 64}
        plan = lyric_anchor.lyric_anchor_plan(bundle(
            measured=measured, film={"name": ""},
            source={"words": known(), "audio": ""}))
        self.assertEqual(plan["errors"], 8)
        self.assertIs(plan["ok"], False)

    def test_low_ratio_warning_pulls_readiness(self):
        words = known()
        asr = [{"word": w, "start_s": 0.5 + i * 0.45,
                "end_s": 0.85 + i * 0.45}
               for i, w in enumerate(words)]
        for idx in (1, 4, 7):
            asr[idx] = dict(asr[idx], word="همهمة")
        measured = lyric_anchor.lyric_anchor_align(
            words, asr, duration_s=6.0)
        self.assertEqual(measured["anchor_ratio"], 0.7)
        plan = lyric_anchor.lyric_anchor_plan(
            bundle(measured=measured))
        self.assertEqual(codes(plan), ["lyric-anchor-ratio-low"])
        self.assertIs(plan["ok"], True)
        self.assertIs(plan["lyric_anchor_ready"], False)

    def test_run_warning_and_long_run_error(self):
        measured = dict(bundle()["measured"])
        measured["max_unanchored_run"] = 3
        plan = lyric_anchor.lyric_anchor_plan(
            bundle(measured=measured))
        self.assertIn("lyric-anchor-run", codes(plan))
        measured["max_unanchored_run"] = 5
        plan = lyric_anchor.lyric_anchor_plan(
            bundle(measured=measured))
        self.assertIn("lyric-anchor-run-long", codes(plan))

    def test_timing_invalid_variants(self):
        for mutate in (
                lambda t: t[0].update(end_s=0.52),      # قصيرة
                lambda t: t[0].update(end_s=4.5),       # طويلة
                lambda t: t[-1].update(end_s=6.5),      # خارج
                lambda t: t[1].update(start_s=0.8)):    # تداخل
            measured = dict(bundle()["measured"])
            timings = [dict(t) for t in measured["timings"]]
            mutate(timings)
            measured["timings"] = timings
            measured["sha256"] = lyric_anchor._timings_hash(
                timings)
            plan = lyric_anchor.lyric_anchor_plan(
                bundle(measured=measured))
            self.assertIn("lyric-anchor-timing-invalid",
                          codes(plan))

    def test_verbatim_mismatch(self):
        measured = dict(bundle()["measured"])
        timings = [dict(t) for t in measured["timings"]]
        timings[5]["word"] = "شيء"
        measured["timings"] = timings
        measured["sha256"] = lyric_anchor._timings_hash(timings)
        plan = lyric_anchor.lyric_anchor_plan(
            bundle(measured=measured))
        self.assertIn("lyric-anchor-verbatim-mismatch",
                      codes(plan))
        self.assertIs(plan["complete"], False)

    def test_sha_mismatch(self):
        measured = dict(bundle()["measured"])
        measured["sha256"] = "f" * 64
        plan = lyric_anchor.lyric_anchor_plan(
            bundle(measured=measured))
        self.assertIn("lyric-anchor-sha-mismatch", codes(plan))
        self.assertIs(plan["complete"], False)

    def test_status_unknown(self):
        measured = dict(bundle()["measured"])
        measured["status"] = "running"
        plan = lyric_anchor.lyric_anchor_plan(
            bundle(measured=measured))
        self.assertIn("lyric-anchor-status-unknown", codes(plan))

    def test_accepted_waives_but_not_verified(self):
        words = known()
        asr = [{"word": w, "start_s": 0.5 + i * 0.45,
                "end_s": 0.85 + i * 0.45}
               for i, w in enumerate(words)]
        for idx in (1, 4, 7):
            asr[idx] = dict(asr[idx], word="همهمة")
        measured = lyric_anchor.lyric_anchor_align(
            words, asr, duration_s=6.0)
        plan = lyric_anchor.lyric_anchor_plan(bundle(
            measured=measured,
            accepted=[{"code": "lyric-anchor-ratio-low",
                       "reason": "سمعت المستوفاة بنفسي"}]))
        self.assertEqual(plan["waived"],
                         ["lyric-anchor-ratio-low"])
        self.assertEqual(plan["warnings"], 0)
        self.assertIs(plan["lyric_anchor_ready"], False)

    def test_accepted_needs_reason_and_known_code(self):
        plan = lyric_anchor.lyric_anchor_plan(bundle(accepted=[
            {"code": "lyric-anchor-ratio-low", "reason": ""},
            {"code": "lyric-anchor-nope", "reason": "سبب"}]))
        self.assertIn("lyric-anchor-accept-no-reason",
                      codes(plan))
        self.assertIn("lyric-anchor-accept-unknown-code",
                      codes(plan))

    def test_check_rederives_and_coverage(self):
        plan = lyric_anchor.lyric_anchor_plan(bundle())
        result = lyric_anchor.lyric_anchor_check(plan)
        self.assertIs(result["lyric_anchor_ready"], True)
        self.assertEqual(result["coverage"]["total"], 6)
        self.assertEqual(result["coverage"]["enforced"], 6)
        self.assertEqual(result["coverage"]["guarantees"],
                         ["declared", "anchors", "coverage",
                          "timing", "verbatim", "output"])
        with self.assertRaises(ValueError):
            lyric_anchor.lyric_anchor_check({"kind": "other"})

    def test_report_and_text(self):
        report = lyric_anchor.lyric_anchor_report(
            lyric_anchor.lyric_anchor_plan(bundle()))
        self.assertEqual(report["by_code"], {})
        self.assertIn("SHIPS", report["text"])


class HandlerTests(unittest.TestCase):
    def test_handler_align_mode(self):
        result = core.execute("film.lyric_anchor", {
            "film": {"name": "dua-reel-v3"},
            "source": {"words": known(),
                       "audio": "dua-voice.wav"},
            "asr_words": asr_good(), "duration_s": 6.0})
        self.assertEqual(result["capability"],
                         "film.lyric_anchor")
        body = result["result"]
        self.assertEqual(body["mode"], "align")
        self.assertIs(body["lyric_anchor_ready"], True)
        self.assertEqual(len(body["timings"]), 10)
        self.assertEqual(body["timings"][5]["word"], "في")

    def test_handler_align_from_words_string(self):
        result = core.execute("film.lyric_anchor", {
            "film": {"name": "dua-reel-v3"},
            "source": {"audio": "dua-voice.wav"},
            "words": " ".join(known()),
            "asr_words": asr_good(), "duration_s": 6.0})
        self.assertIs(result["result"]["lyric_anchor_ready"],
                      True)

    def test_handler_declared_mode(self):
        result = core.execute("film.lyric_anchor", bundle())
        self.assertEqual(result["result"]["mode"], "declared")
        self.assertIs(result["result"]["lyric_anchor_ready"],
                      True)

    def test_handler_rejects_empty(self):
        with self.assertRaises(ValueError):
            core.execute("film.lyric_anchor",
                         {"film": {"name": "x"}})

    def test_registered_and_planned(self):
        self.assertIn("film.lyric_anchor", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 371)
        plan = core.plan("مرساة كلمات الدعاء على asr")
        self.assertIn("film.lyric_anchor",
                      [s["id"] for s in plan["steps"]])
        plan = core.plan("lyric anchor alignment")
        self.assertIn("film.lyric_anchor",
                      [s["id"] for s in plan["steps"]])


if __name__ == "__main__":
    unittest.main()
