"""اختبارات بوابة كشف النشاط الصوتي film.vad_gate
(دلتا القلم بعد 8a93abf حتى 38bc4c0)."""

import hashlib
import json
import math
import random
import unittest

from white_rose import core, vad_gate


def samples(phrases=((0.5, 1.2, 180), (2.5, 1.6, 150),
                     (4.7, 1.0, 200)), total_s=6.2):
    """صوت اصطناعي حتمي: عبارات توافقية في ضوضاء غرفة هادئة."""
    rng = random.Random(7)
    sr = 16000
    out = [rng.gauss(0, 0.001) for _ in range(int(total_s * sr))]
    for start, dur, freq in phrases:
        count = int(dur * sr)
        base = int(start * sr)
        for i in range(count):
            t = i / sr
            env = min(1.0, i / (0.05 * sr),
                      (count - i) / (0.05 * sr))
            out[base + i] += env * (
                0.35 * math.sin(2 * math.pi * freq * t)
                + 0.15 * math.sin(2 * math.pi * 2 * freq * t))
    return out


def bundle(measured=None, **over):
    base = {"film": {"name": "dua-reel-v3"},
            "source": {"audio": "dua-voice.wav"},
            "measured": measured if measured is not None
            else vad_gate.vad_segment(samples())}
    base.update(over)
    return base


def codes(plan):
    return [f["code"] for f in plan["findings"]]


class SegmentTests(unittest.TestCase):
    def test_three_phrases_segmented(self):
        m = vad_gate.vad_segment(samples())
        self.assertEqual(m["status"], "completed")
        self.assertEqual(m["segment_count"], 3)
        self.assertEqual(m["duration_s"], 6.2)
        self.assertEqual(m["frame_count"], 310)
        self.assertAlmostEqual(m["speech_ratio"], 0.6903,
                               places=3)
        self.assertEqual(m["max_gap_s"], 0.64)

    def test_segment_bounds_and_levels(self):
        m = vad_gate.vad_segment(samples())
        first = m["segments"][0]
        self.assertEqual((first["start_s"], first["end_s"]),
                         (0.42, 1.78))
        self.assertAlmostEqual(first["peak_dbfs"], -7.2,
                               delta=0.05)
        self.assertLess(first["rms_dbfs"], first["peak_dbfs"])
        for seg in m["segments"]:
            self.assertGreaterEqual(seg["duration_s"], 0.12)
            self.assertLessEqual(seg["end_s"], m["duration_s"])

    def test_silences_complement_segments(self):
        m = vad_gate.vad_segment(samples())
        self.assertEqual(len(m["silences"]), 4)
        total = sum(s["duration_s"] for s in m["silences"]) \
            + m["speech_s"]
        self.assertAlmostEqual(total, m["duration_s"],
                               delta=0.01)
        self.assertEqual(m["silences"][1]["duration_s"], 0.64)

    def test_adaptive_threshold_from_noise_floor(self):
        m = vad_gate.vad_segment(samples())
        self.assertAlmostEqual(m["noise_floor_dbfs"], -60.23,
                               delta=0.5)
        self.assertAlmostEqual(
            m["threshold_dbfs"],
            min(-30.0, max(-55.0, m["noise_floor_dbfs"] + 12.0)),
            delta=0.01)

    def test_sha_pins_segment_list(self):
        m = vad_gate.vad_segment(samples())
        canonical = json.dumps(m["segments"], sort_keys=True,
                               separators=(",", ":"))
        self.assertEqual(m["sha256"], hashlib.sha256(
            canonical.encode("utf-8")).hexdigest())

    def test_deterministic(self):
        self.assertEqual(vad_gate.vad_segment(samples()),
                         vad_gate.vad_segment(samples()))

    def test_short_gap_merges(self):
        # عبارتان بفجوة 0.2ث تُدمجان (min_silence 0.35)
        m = vad_gate.vad_segment(samples(
            phrases=((0.5, 1.0, 180), (1.7, 1.0, 150)),
            total_s=3.5))
        self.assertEqual(m["segment_count"], 1)

    def test_click_dropped(self):
        # دفعة 0.05ث أقصر من min_speech 0.15 تُسقَط
        m = vad_gate.vad_segment(samples(
            phrases=((0.5, 0.05, 180), (2.0, 1.2, 150)),
            total_s=4.0))
        self.assertEqual(m["segment_count"], 1)
        self.assertGreater(m["segments"][0]["start_s"], 1.5)

    def test_explicit_threshold(self):
        m = vad_gate.vad_segment(samples(), threshold_db=-20.0)
        self.assertEqual(m["threshold_dbfs"], -20.0)
        self.assertGreaterEqual(m["segment_count"], 1)

    def test_pure_silence_no_segments(self):
        m = vad_gate.vad_segment([0.0] * 16000)
        self.assertEqual(m["segment_count"], 0)
        self.assertEqual(m["speech_ratio"], 0.0)
        self.assertEqual(m["silences"][0]["duration_s"], 1.0)

    def test_empty_input_failed(self):
        m = vad_gate.vad_segment([])
        self.assertEqual(m["status"], "failed")
        self.assertEqual(m["segments"], [])

    def test_bad_samples_rejected(self):
        with self.assertRaises(ValueError):
            vad_gate.vad_segment([0.1, float("nan")])
        with self.assertRaises(ValueError):
            vad_gate.vad_segment([0.1], sample_rate=0)


class GateTests(unittest.TestCase):
    def test_good_bundle_ready(self):
        plan = vad_gate.vad_plan(bundle())
        self.assertEqual(plan["errors"], 0)
        self.assertEqual(plan["warnings"], 0)
        self.assertIs(plan["vad_ready"], True)
        self.assertIs(plan["vad_verified"], True)
        self.assertEqual(plan["facts"]["segment_count"], 3)

    def test_undeclared_film_and_source(self):
        plan = vad_gate.vad_plan(bundle(
            film={"name": ""}, source={"audio": ""}))
        self.assertIn("vad-film-undeclared", codes(plan))
        self.assertIn("vad-source-undeclared", codes(plan))
        self.assertIs(plan["complete"], False)
        self.assertIs(plan["vad_ready"], False)

    def test_synthetic_failure_eight_errors(self):
        measured = {
            "status": "failed", "duration_s": 6.2,
            "segment_count": 0, "speech_ratio": 0.0,
            "max_gap_s": 0.0, "min_segment_s": 0.0,
            "peak_dbfs": 2.5, "noise_floor_dbfs": -10.0,
            "threshold_dbfs": -30.0, "segments": [],
            "sha256": "0" * 64}
        plan = vad_gate.vad_plan(bundle(
            measured=measured, film={"name": ""},
            source={"audio": ""}))
        self.assertEqual(plan["errors"], 8)
        self.assertIs(plan["ok"], False)

    def test_long_gap_warning_pulls_readiness(self):
        measured = vad_gate.vad_segment(samples(
            phrases=((0.5, 1.2, 180), (6.7, 1.2, 150)),
            total_s=8.4))
        plan = vad_gate.vad_plan(bundle(measured=measured))
        self.assertEqual(codes(plan), ["vad-gap-long"])
        self.assertIs(plan["ok"], True)
        self.assertIs(plan["vad_ready"], False)

    def test_sparse_speech_warning(self):
        measured = dict(vad_gate.vad_segment(samples()))
        measured["speech_ratio"] = 0.05
        plan = vad_gate.vad_plan(bundle(measured=measured))
        self.assertIn("vad-speech-sparse", codes(plan))

    def test_speech_everything_error(self):
        measured = dict(vad_gate.vad_segment(samples()))
        measured["speech_ratio"] = 0.99
        plan = vad_gate.vad_plan(bundle(measured=measured))
        self.assertIn("vad-speech-everything", codes(plan))

    def test_overlap_and_out_of_bounds(self):
        measured = dict(vad_gate.vad_segment(samples()))
        segs = [dict(s) for s in measured["segments"]]
        segs[1]["start_s"] = segs[0]["end_s"] - 0.1
        measured["segments"] = segs
        measured["sha256"] = vad_gate._segment_hash(segs)
        plan = vad_gate.vad_plan(bundle(measured=measured))
        self.assertIn("vad-segments-overlap", codes(plan))
        segs[1]["start_s"] = 2.42
        segs[-1]["end_s"] = 99.0
        measured["sha256"] = vad_gate._segment_hash(segs)
        plan = vad_gate.vad_plan(bundle(measured=measured))
        self.assertIn("vad-segment-out-of-bounds", codes(plan))

    def test_count_mismatch_and_short_segment(self):
        measured = dict(vad_gate.vad_segment(samples()))
        measured["segment_count"] = 9
        measured["min_segment_s"] = 0.05
        plan = vad_gate.vad_plan(bundle(measured=measured))
        self.assertIn("vad-segment-count-mismatch", codes(plan))
        self.assertIn("vad-segment-too-short", codes(plan))

    def test_sha_mismatch(self):
        measured = dict(vad_gate.vad_segment(samples()))
        measured["sha256"] = "f" * 64
        plan = vad_gate.vad_plan(bundle(measured=measured))
        self.assertIn("vad-sha-mismatch", codes(plan))
        self.assertIs(plan["complete"], False)

    def test_accepted_waives_but_not_verified(self):
        measured = vad_gate.vad_segment(samples(
            phrases=((0.5, 1.2, 180), (6.7, 1.2, 150)),
            total_s=8.4))
        plan = vad_gate.vad_plan(bundle(
            measured=measured,
            accepted=[{"code": "vad-gap-long",
                       "reason": "وقفة مقصودة بين الدعاءين"}]))
        self.assertEqual(plan["waived"], ["vad-gap-long"])
        self.assertEqual(plan["warnings"], 0)
        self.assertIs(plan["vad_ready"], False)

    def test_accepted_needs_reason_and_known_code(self):
        plan = vad_gate.vad_plan(bundle(accepted=[
            {"code": "vad-gap-long", "reason": ""},
            {"code": "vad-nope", "reason": "سبب"}]))
        self.assertIn("vad-accept-no-reason", codes(plan))
        self.assertIn("vad-accept-unknown-code", codes(plan))

    def test_check_rederives_and_coverage(self):
        plan = vad_gate.vad_plan(bundle())
        result = vad_gate.vad_check(plan)
        self.assertIs(result["vad_ready"], True)
        self.assertEqual(result["coverage"]["total"], 6)
        self.assertEqual(result["coverage"]["enforced"], 6)
        with self.assertRaises(ValueError):
            vad_gate.vad_check({"kind": "other"})

    def test_report_and_text(self):
        report = vad_gate.vad_report(vad_gate.vad_plan(bundle()))
        self.assertEqual(report["by_code"], {})
        self.assertIn("SHIPS", report["text"])


class HandlerTests(unittest.TestCase):
    def test_handler_segment_mode(self):
        result = core.execute("film.vad_gate", {
            "film": {"name": "dua-reel-v3"},
            "source": {"audio": "dua-voice.wav"},
            "samples": samples()})
        self.assertEqual(result["capability"], "film.vad_gate")
        body = result["result"]
        self.assertEqual(body["mode"], "segment")
        self.assertIs(body["vad_ready"], True)
        self.assertEqual(len(body["segments"]), 3)
        self.assertEqual(len(body["silences"]), 4)

    def test_handler_declared_mode(self):
        result = core.execute("film.vad_gate", bundle())
        self.assertEqual(result["result"]["mode"], "declared")
        self.assertIs(result["result"]["vad_ready"], True)

    def test_handler_rejects_empty(self):
        with self.assertRaises(ValueError):
            core.execute("film.vad_gate",
                         {"film": {"name": "x"}})

    def test_registered_and_planned(self):
        self.assertIn("film.vad_gate", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 158)
        plan = core.plan("قسّم صوت الدعاء كلام وصمت vad")
        self.assertIn("film.vad_gate",
                      [s["id"] for s in plan["steps"]])


if __name__ == "__main__":
    unittest.main()
