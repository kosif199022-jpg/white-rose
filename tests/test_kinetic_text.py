"""اختبارات بوابة النص الحركي film.kinetic_text
(دلتا القلم بعد 3fb9d7f حتى 9f24d00)."""

import hashlib
import json
import unittest

from white_rose import core, kinetic_text


def timed():
    return [{"word": w, "start_s": round(i * 0.6, 2),
             "end_s": round(i * 0.6 + 0.55, 2)}
            for i, w in enumerate(
                "اللهم اني اسالك العفو والعافية في الدنيا"
                .split())]


def bundle(measured=None, **over):
    base = {"film": {"name": "dua-reel-v3"},
            "source": {"words": [w["word"] for w in timed()],
                       "timings": "whisper-word-timings"},
            "measured": measured if measured is not None
            else kinetic_text.kinetic_text_sample(timed())}
    base.update(over)
    return base


def codes(plan):
    return [f["code"] for f in plan["findings"]]


class SampleTests(unittest.TestCase):
    def test_facts_match_pen_demo(self):
        m = bundle()["measured"]
        self.assertEqual(m["status"], "completed")
        self.assertEqual(m["word_count"], 7)
        self.assertEqual(m["frame_count"], 133)
        self.assertEqual(m["fps"], 30)
        self.assertEqual(m["duration_s"], 4.4)
        self.assertIs(m["shaped_once"], True)
        self.assertEqual(m["max_scale"], 1.12)
        self.assertEqual(m["max_dy_jump_px"], 7.87)
        self.assertEqual(m["max_opacity_jump"], 0.2811)
        self.assertEqual(m["max_scale_jump"], 0.0445)
        self.assertEqual(m["active_frames"], 119)

    def test_shaped_once_every_frame(self):
        m = bundle()["measured"]
        declared = [w["word"] for w in timed()]
        for fr in m["frames"]:
            self.assertEqual([st["word"] for st in fr["words"]],
                             declared)

    def test_first_word_settles(self):
        mid = bundle()["measured"]["frames"][60]["words"][0]
        self.assertEqual(mid["dy_px"], 0.0)
        self.assertEqual(mid["opacity"], 1.0)
        self.assertLess(mid["scale"], 1.02)
        self.assertIs(mid["active"], False)

    def test_invisible_before_start_and_exit_fade(self):
        m = bundle()["measured"]
        self.assertIs(m["frames"][0]["words"][3]["visible"],
                      False)
        self.assertEqual(m["frames"][0]["words"][3]["opacity"],
                         0.0)
        last = m["frames"][-1]["words"][0]
        self.assertLess(last["opacity"], 0.05)

    def test_active_word_highlighted(self):
        m = bundle()["measured"]
        # الكلمة الثانية نشطة عند t=0.9 (إطار 27) وقد دخلت
        st = m["frames"][27]["words"][1]
        self.assertIs(st["active"], True)
        self.assertGreater(st["scale"], 1.05)

    def test_tuple_words_accepted(self):
        m = kinetic_text.kinetic_text_sample(
            [("يا", 0.0, 0.5), ("رب", 0.6, 1.1),
             ("العالمين", 1.2, 1.9)])
        self.assertEqual(m["status"], "completed")
        self.assertEqual(m["word_count"], 3)

    def test_sha_pins_frames_and_deterministic(self):
        m = bundle()["measured"]
        canonical = json.dumps(m["frames"], sort_keys=True,
                               separators=(",", ":"),
                               ensure_ascii=False)
        self.assertEqual(m["sha256"], hashlib.sha256(
            canonical.encode("utf-8")).hexdigest())
        self.assertEqual(bundle()["measured"], m)

    def test_empty_and_bad_params_failed(self):
        self.assertEqual(kinetic_text.kinetic_text_sample(
            [])["status"], "failed")
        self.assertEqual(kinetic_text.kinetic_text_sample(
            timed(), fps=0)["status"], "failed")
        self.assertEqual(kinetic_text.kinetic_text_sample(
            timed(), enter_s=0)["status"], "failed")
        self.assertEqual(kinetic_text.kinetic_text_sample(
            timed(), exit_s=-1)["status"], "failed")

    def test_bad_inputs_rejected(self):
        with self.assertRaises(ValueError):
            kinetic_text.kinetic_text_sample(
                [{"word": "يا", "start_s": "x", "end_s": 1}])
        with self.assertRaises(ValueError):
            kinetic_text.kinetic_text_sample(timed(),
                                             fps=float("nan"))
        with self.assertRaises(ValueError):
            kinetic_text.kinetic_text_sample(
                timed(), rise_px=float("inf"))


class GateTests(unittest.TestCase):
    def test_good_bundle_ready(self):
        plan = kinetic_text.kinetic_text_plan(bundle())
        self.assertEqual(plan["errors"], 0)
        self.assertEqual(plan["warnings"], 0)
        self.assertIs(plan["kinetic_text_ready"], True)
        self.assertIs(plan["kinetic_text_verified"], True)
        self.assertEqual(plan["facts"]["frame_count"], 133)
        self.assertEqual(plan["facts"]["max_scale"], 1.12)

    def test_undeclared_film_timings_words(self):
        plan = kinetic_text.kinetic_text_plan(bundle(
            film={"name": ""},
            source={"words": ["يا"], "timings": ""}))
        self.assertIn("kinetic-text-film-undeclared",
                      codes(plan))
        self.assertIn("kinetic-text-timings-undeclared",
                      codes(plan))
        self.assertIn("kinetic-text-words-undeclared",
                      codes(plan))
        self.assertIs(plan["complete"], False)
        self.assertIs(plan["kinetic_text_ready"], False)

    def test_synthetic_failure_eight_errors(self):
        measured = {
            "status": "failed", "word_count": 7, "fps": 120,
            "frame_count": 10, "duration_s": 4.4,
            "words": bundle()["measured"]["words"],
            "frames": [], "shaped_once": False,
            "max_dy_jump_px": 30.0, "max_opacity_jump": 0.2,
            "max_scale": 1.6, "active_frames": 0,
            "sha256": "0" * 64}
        plan = kinetic_text.kinetic_text_plan(bundle(
            measured=measured, film={"name": ""},
            source={"words": [w["word"] for w in timed()],
                    "timings": ""}))
        self.assertEqual(plan["errors"], 8)
        self.assertEqual(plan["warnings"], 0)
        self.assertIs(plan["ok"], False)
        self.assertIs(plan["complete"], False)

    def test_dy_jump_warning_pulls_readiness(self):
        measured = kinetic_text.kinetic_text_sample(
            timed(), rise_px=40.0)
        self.assertEqual(measured["max_dy_jump_px"], 11.243)
        plan = kinetic_text.kinetic_text_plan(
            bundle(measured=measured))
        self.assertEqual(codes(plan), ["kinetic-text-dy-jump"])
        self.assertIs(plan["ok"], True)
        self.assertIs(plan["kinetic_text_ready"], False)
        self.assertIs(plan["complete"], True)

    def test_opacity_and_dy_warnings_and_pops(self):
        measured = kinetic_text.kinetic_text_sample(
            timed(), enter_s=0.2)
        plan = kinetic_text.kinetic_text_plan(
            bundle(measured=measured))
        self.assertIn("kinetic-text-opacity-jump", codes(plan))
        self.assertIn("kinetic-text-dy-jump", codes(plan))
        measured = kinetic_text.kinetic_text_sample(
            timed(), enter_s=0.1, rise_px=60.0)
        plan = kinetic_text.kinetic_text_plan(
            bundle(measured=measured))
        self.assertIn("kinetic-text-opacity-pop", codes(plan))
        self.assertIn("kinetic-text-dy-pop", codes(plan))

    def test_timing_bad_unordered_short_fps(self):
        measured = dict(bundle()["measured"])
        words = [dict(w) for w in measured["words"]]
        words[1]["start_s"] = 0.1  # يتداخل مع الأولى
        measured["words"] = words
        plan = kinetic_text.kinetic_text_plan(
            bundle(measured=measured))
        self.assertIn("kinetic-text-timing-bad", codes(plan))
        measured = dict(bundle()["measured"], fps=8)
        plan = kinetic_text.kinetic_text_plan(
            bundle(measured=measured))
        self.assertIn("kinetic-text-timing-bad", codes(plan))

    def test_split_word_blocked(self):
        measured = dict(bundle()["measured"])
        frames = []
        for fr in measured["frames"]:
            states = [dict(st) for st in fr["words"]]
            states[0]["word"] = states[0]["word"][:2]
            frames.append(dict(fr, words=states))
        measured["frames"] = frames
        measured["sha256"] = kinetic_text._frames_hash(frames)
        plan = kinetic_text.kinetic_text_plan(
            bundle(measured=measured))
        self.assertIn("kinetic-text-shaped-broken", codes(plan))
        self.assertIs(plan["complete"], False)

    def test_emphasis_bad(self):
        measured = kinetic_text.kinetic_text_sample(
            timed(), highlight_scale=1.4)
        plan = kinetic_text.kinetic_text_plan(
            bundle(measured=measured))
        self.assertIn("kinetic-text-emphasis-bad", codes(plan))
        measured = dict(bundle()["measured"], active_frames=0)
        plan = kinetic_text.kinetic_text_plan(
            bundle(measured=measured))
        self.assertIn("kinetic-text-emphasis-bad", codes(plan))

    def test_sha_tamper_blocked(self):
        measured = dict(bundle()["measured"])
        frames = [dict(fr) for fr in measured["frames"]]
        frames[10] = dict(frames[10], t=9.99)
        measured["frames"] = frames
        plan = kinetic_text.kinetic_text_plan(
            bundle(measured=measured))
        self.assertEqual(codes(plan),
                         ["kinetic-text-sha-mismatch"])

    def test_status_unknown(self):
        measured = dict(bundle()["measured"], status="running")
        plan = kinetic_text.kinetic_text_plan(
            bundle(measured=measured))
        self.assertIn("kinetic-text-status-unknown", codes(plan))

    def test_accepted_waives_but_not_verified(self):
        measured = kinetic_text.kinetic_text_sample(
            timed(), rise_px=40.0)
        plan = kinetic_text.kinetic_text_plan(bundle(
            measured=measured,
            accepted=[{"code": "kinetic-text-dy-jump",
                       "reason": "checked on sheet"}]))
        self.assertEqual(plan["waived"], ["kinetic-text-dy-jump"])
        self.assertEqual(plan["warnings"], 0)
        self.assertIs(plan["kinetic_text_ready"], False)

    def test_accepted_needs_reason_and_known_code(self):
        plan = kinetic_text.kinetic_text_plan(bundle(accepted=[
            {"code": "kinetic-text-dy-jump", "reason": ""},
            {"code": "kinetic-text-nope", "reason": "سبب"}]))
        self.assertIn("kinetic-text-accept-no-reason",
                      codes(plan))
        self.assertIn("kinetic-text-accept-unknown-code",
                      codes(plan))

    def test_check_rederives_and_coverage(self):
        plan = kinetic_text.kinetic_text_plan(bundle())
        result = kinetic_text.kinetic_text_check(plan)
        self.assertIs(result["kinetic_text_ready"], True)
        self.assertEqual(result["coverage"]["total"], 6)
        self.assertEqual(result["coverage"]["enforced"], 6)
        self.assertEqual(result["coverage"]["guarantees"],
                         ["declared", "timing", "shaped",
                          "motion", "emphasis", "output"])
        with self.assertRaises(ValueError):
            kinetic_text.kinetic_text_check({"kind": "other"})

    def test_report_and_text(self):
        report = kinetic_text.kinetic_text_report(
            kinetic_text.kinetic_text_plan(bundle()))
        self.assertEqual(report["by_code"], {})
        self.assertIn("SHIPS", report["text"])


class HandlerTests(unittest.TestCase):
    def test_handler_sample_mode(self):
        result = core.execute("film.kinetic_text", {
            "film": {"name": "dua-reel-v3"},
            "source": {"words": [w["word"] for w in timed()],
                       "timings": "whisper-word-timings"},
            "words": timed()})
        self.assertEqual(result["capability"],
                         "film.kinetic_text")
        body = result["result"]
        self.assertEqual(body["mode"], "sample")
        self.assertIs(body["kinetic_text_ready"], True)
        self.assertEqual(len(body["frames"]), 133)
        self.assertEqual(body["frames"][0]["words"][0]["word"],
                         "اللهم")

    def test_handler_sample_derives_declared_words(self):
        result = core.execute("film.kinetic_text", {
            "film": {"name": "dua-reel-v3"},
            "source": {"timings": "whisper-word-timings"},
            "words": timed()})
        self.assertIs(result["result"]["kinetic_text_ready"],
                      True)

    def test_handler_declared_mode(self):
        result = core.execute("film.kinetic_text", bundle())
        self.assertEqual(result["result"]["mode"], "declared")
        self.assertIs(result["result"]["kinetic_text_ready"],
                      True)

    def test_handler_rejects_empty(self):
        with self.assertRaises(ValueError):
            core.execute("film.kinetic_text",
                         {"film": {"name": "x"}})

    def test_registered_and_planned(self):
        self.assertIn("film.kinetic_text", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 252)
        plan = core.plan("نص حركي عينة إطارات كلمات موقتة")
        self.assertIn("film.kinetic_text",
                      [s["id"] for s in plan["steps"]])
        plan = core.plan("kinetic text sample frames")
        self.assertIn("film.kinetic_text",
                      [s["id"] for s in plan["steps"]])


if __name__ == "__main__":
    unittest.main()
