"""اختبارات بوابة film.retake (تجميع أفضل لقطة لكل كلمة).

العينة الاصطناعية نفسها التي يبنيها إثبات القلم الحي
(دعاء 4 كلمات من لقطتين عند 8000Hz)؛ قاموس التقرير
وهاشاته معاد إنتاجها حرفيًا: الجيدة sha ‏6551e5f3…
والتحذيرية cab7332b… والسيئة 4 أخطاء بنفس الأكواد.
"""
import copy
import hashlib
import io
import json
import math
import struct
import unittest
import wave

from white_rose import core, retake

SCRIPT = ["اللهم", "اشرح", "لي", "صدري"]
PEN_GOOD_SHA = ("6551e5f3edc5b2ca76e204cb47eae1f8f250dcb"
                "2604abb50c0a3aa6714613f94")
PEN_WARN_SHA = ("cab7332b6597cbb623223e912bed16243518d3ca"
                "2cf87ee75b4d32aa8b495d74")


def make_take(tid, freqs, confs, amp=0.4):
    sr = 8000
    samples = [0.0] * int(0.05 * sr)
    words = []
    t = 0.05
    for (word, freq), conf in zip(zip(SCRIPT, freqs), confs):
        n = int(0.30 * sr)
        for i in range(n):
            env = math.sin(math.pi * i / n) ** 2
            samples.append(amp * env * math.sin(
                2 * math.pi * freq * i / sr))
        words.append({"word": word, "start": round(t, 3),
                      "end": round(t + 0.30, 3),
                      "confidence": conf})
        t += 0.30
        samples += [0.0] * int(0.15 * sr)
        t += 0.15
    return {"id": tid,
            "samples": [round(v, 5) for v in samples],
            "words": words}


def make_takes():
    return [make_take("take-1", [180, 200, 220, 240],
                      [0.95, 0.62, 0.93, 0.58]),
            make_take("take-2", [175, 205, 215, 245],
                      [0.70, 0.96, 0.71, 0.94], amp=0.25)]


def bundle(takes=None, rendered=None, film=None, source=None):
    takes = make_takes() if takes is None else takes
    if rendered is None:
        rendered = retake.retake_splice(
            takes, SCRIPT, sample_rate=8000)
    return {"film": film or {"name": "dua-v1"},
            "source": ("dua takes 2026-12-10"
                       if source is None else source),
            "script": SCRIPT, "takes": takes,
            "sample_rate": 8000, "crossfade_ms": 12.0,
            "rendered": rendered,
            "status": rendered.get("status"),
            "accepted": []}


def codes(result):
    return [f["code"] for f in result["findings"]]


class SpliceTests(unittest.TestCase):
    def test_pen_proof_good_exact(self):
        facts = retake.retake_splice(
            make_takes(), SCRIPT, sample_rate=8000)
        self.assertEqual(facts["sha256"], PEN_GOOD_SHA)
        self.assertEqual(facts["words"], 4)
        self.assertEqual(facts["takes_used"],
                         ["take-1", "take-2"])
        self.assertEqual(facts["duration_s"], 1.674)
        self.assertEqual(facts["peak"], 0.4)
        self.assertEqual(facts["max_join_jump"], 0.0)
        self.assertEqual(facts["min_confidence"], 0.93)
        self.assertEqual(facts["status"], "completed")

    def test_best_take_per_word(self):
        facts = retake.retake_splice(
            make_takes(), SCRIPT, sample_rate=8000)
        self.assertEqual(
            [s["take"] for s in facts["segments"]],
            ["take-1", "take-2", "take-1", "take-2"])
        self.assertEqual(
            [s["confidence"] for s in facts["segments"]],
            [0.95, 0.96, 0.93, 0.94])

    def test_cuts_in_pause_midpoints(self):
        facts = retake.retake_splice(
            make_takes(), SCRIPT, sample_rate=8000)
        for seg in facts["segments"]:
            self.assertLessEqual(seg["cut_start"],
                                 seg["word_start"])
            self.assertGreaterEqual(seg["cut_end"],
                                    seg["word_end"])
        first = facts["segments"][0]
        self.assertEqual((first["cut_start"],
                          first["cut_end"]), (0.02, 0.425))

    def test_joins_measured(self):
        facts = retake.retake_splice(
            make_takes(), SCRIPT, sample_rate=8000)
        self.assertEqual(len(facts["joins"]), 3)
        for join in facts["joins"]:
            self.assertEqual(join["jump"], 0.0)
            self.assertEqual(join["crossfade_ms"], 12.0)

    def test_gain_capped(self):
        facts = retake.retake_splice(
            make_takes(), SCRIPT, sample_rate=8000)
        for seg in facts["segments"]:
            self.assertGreaterEqual(seg["gain"], 0.5)
            self.assertLessEqual(seg["gain"], 2.0)

    def test_wav_bytes_hash_to_pcm(self):
        facts = retake.retake_splice(
            make_takes(), SCRIPT, sample_rate=8000)
        data = retake.retake_wav_bytes(
            make_takes(), SCRIPT, sample_rate=8000)
        with wave.open(io.BytesIO(data)) as wav:
            self.assertEqual(wav.getnchannels(), 1)
            self.assertEqual(wav.getsampwidth(), 2)
            self.assertEqual(wav.getframerate(), 8000)
            pcm = wav.readframes(wav.getnframes())
        self.assertEqual(hashlib.sha256(pcm).hexdigest(),
                         facts["pcm_sha256"])
        self.assertEqual(len(pcm) // 2, facts["samples"])

    def test_deterministic(self):
        a = retake.retake_splice(
            make_takes(), SCRIPT, sample_rate=8000)
        b = retake.retake_splice(
            make_takes(), SCRIPT, sample_rate=8000)
        self.assertEqual(a, b)

    def test_missing_word_refused(self):
        with self.assertRaisesRegex(ValueError, "no take"):
            retake.retake_splice(
                make_takes(), SCRIPT + ["يا"],
                sample_rate=8000)

    def test_budgets_refuse(self):
        with self.assertRaises(ValueError):
            retake.retake_splice([], SCRIPT)
        with self.assertRaises(ValueError):
            retake.retake_splice(make_takes(), [])
        with self.assertRaises(ValueError):
            retake.retake_splice(
                make_takes() * 5, SCRIPT, sample_rate=8000)
        with self.assertRaises(ValueError):
            retake.retake_splice(
                make_takes(), SCRIPT, sample_rate=4000)
        with self.assertRaises(ValueError):
            retake.retake_splice(
                make_takes(), SCRIPT, sample_rate=8000,
                crossfade_ms=101)

    def test_invalid_takes_refused(self):
        takes = make_takes()
        takes[0]["samples"][10] = 9.9
        with self.assertRaises(ValueError):
            retake.retake_splice(takes, SCRIPT,
                                 sample_rate=8000)
        takes = make_takes()
        takes[1]["id"] = "take-1"
        with self.assertRaisesRegex(ValueError, "unique"):
            retake.retake_splice(takes, SCRIPT,
                                 sample_rate=8000)
        takes = make_takes()
        takes[0]["words"][1]["start"] = 0.1
        with self.assertRaisesRegex(ValueError, "overlap"):
            retake.retake_splice(takes, SCRIPT,
                                 sample_rate=8000)
        takes = make_takes()
        takes[0]["words"][0]["confidence"] = 1.5
        with self.assertRaises(ValueError):
            retake.retake_splice(takes, SCRIPT,
                                 sample_rate=8000)

    def test_zero_crossfade_join_jump(self):
        facts = retake.retake_splice(
            make_takes(), SCRIPT, sample_rate=8000,
            crossfade_ms=0)
        self.assertTrue(all(j["crossfade_ms"] == 0.0
                            for j in facts["joins"]))


class GateTests(unittest.TestCase):
    def test_good_ships_pen_exact(self):
        rep = retake.retake_report(
            retake.retake_plan(bundle()))
        self.assertTrue(rep["ok"])
        self.assertTrue(rep["retake_ready"])
        self.assertTrue(rep["retake_verified"])
        self.assertEqual(rep["findings"], [])
        self.assertEqual(rep["facts"]["sha256"],
                         PEN_GOOD_SHA)
        self.assertEqual(
            rep["text"],
            "retake: 0 error(s), 0 warning(s), "
            "retake_ready=True — SHIPS")

    def test_warn_thin_confidence_pen_exact(self):
        takes = make_takes()
        takes[0]["words"][0]["confidence"] = 0.70
        takes[1]["words"][0]["confidence"] = 0.65
        rep = retake.retake_report(
            retake.retake_plan(bundle(takes=takes)))
        self.assertTrue(rep["ok"])
        self.assertFalse(rep["retake_ready"])
        self.assertEqual(codes(rep),
                         ["retake-confidence-thin"])
        self.assertEqual(rep["facts"]["sha256"],
                         PEN_WARN_SHA)
        self.assertEqual(rep["facts"]["min_confidence"],
                         0.7)

    def test_bad_four_errors_pen_exact(self):
        rendered = copy.deepcopy(retake.retake_splice(
            make_takes(), SCRIPT, sample_rate=8000))
        rendered["pcm_sha256"] = "0" * 64
        rendered["sha256"] = "0" * 64
        rendered["status"] = "failed"
        rep = retake.retake_report(retake.retake_plan(
            bundle(rendered=rendered, film={"name": ""},
                   source="")))
        self.assertFalse(rep["ok"])
        self.assertEqual(rep["errors"], 4)
        self.assertEqual(codes(rep), [
            "retake-film-undeclared",
            "retake-source-undeclared",
            "retake-rendered-mismatch",
            "retake-output-failed"])
        self.assertIn("BLOCKED", rep["text"])

    def test_undeclared_script_and_takes(self):
        rep = retake.retake_report(retake.retake_plan({
            "film": {"name": "x"}, "source": "s",
            "rendered": {}, "status": "completed"}))
        self.assertIn("retake-script-undeclared",
                      codes(rep))
        self.assertIn("retake-takes-undeclared",
                      codes(rep))
        self.assertFalse(rep["complete"])

    def test_too_few_words(self):
        b = bundle()
        b["script"] = SCRIPT[:2]
        rep = retake.retake_report(retake.retake_plan(b))
        self.assertIn("retake-too-few-words", codes(rep))

    def test_confidence_low_error(self):
        takes = make_takes()
        for take in takes:
            take["words"][0]["confidence"] = 0.40
        rep = retake.retake_report(
            retake.retake_plan(bundle(takes=takes)))
        self.assertIn("retake-confidence-low", codes(rep))
        self.assertFalse(rep["ok"])

    def test_single_take_warning(self):
        takes = make_takes()
        for entry in takes[1]["words"]:
            entry["confidence"] = 0.51
        rep = retake.retake_report(
            retake.retake_plan(bundle(takes=takes)))
        self.assertIn("retake-single-take", codes(rep))

    def test_clipping_error(self):
        takes = [make_take("take-1", [180, 200, 220, 240],
                           [0.95] * 4, amp=1.4)]
        rep = retake.retake_report(
            retake.retake_plan(bundle(takes=takes)))
        self.assertIn("retake-clipping", codes(rep))

    def test_invalid_input_finding(self):
        b = bundle()
        b["script"] = SCRIPT + ["يا"]
        rep = retake.retake_report(retake.retake_plan(b))
        self.assertIn("retake-invalid-input", codes(rep))
        self.assertFalse(rep["complete"])

    def test_status_unknown(self):
        b = bundle()
        b["status"] = "running"
        b["rendered"] = dict(b["rendered"],
                             status="running")
        rep = retake.retake_report(retake.retake_plan(b))
        self.assertIn("retake-status-unknown", codes(rep))

    def test_accepted_waiver_needs_reason(self):
        takes = make_takes()
        takes[0]["words"][0]["confidence"] = 0.70
        takes[1]["words"][0]["confidence"] = 0.65
        b = bundle(takes=takes)
        b["accepted"] = [{
            "code": "retake-confidence-thin",
            "reason": "owner approved this take"}]
        rep = retake.retake_report(retake.retake_plan(b))
        self.assertEqual(rep["waived"],
                         ["retake-confidence-thin"])
        self.assertEqual(rep["warnings"], 0)
        # التحذير المعفى ما زال يسحب التحقق والجاهزية
        self.assertFalse(rep["retake_verified"])
        self.assertFalse(rep["retake_ready"])

    def test_accepted_bad_entries(self):
        b = bundle()
        b["accepted"] = [
            {"code": "retake-confidence-thin",
             "reason": ""},
            {"code": "retake-nope", "reason": "x"}]
        rep = retake.retake_report(retake.retake_plan(b))
        self.assertIn("retake-accept-no-reason",
                      codes(rep))
        self.assertIn("retake-accept-unknown-code",
                      codes(rep))

    def test_check_rejects_foreign_plan(self):
        with self.assertRaises(ValueError):
            retake.retake_check({"kind": "doodla"})

    def test_coverage_six_guarantees(self):
        c = retake.retake_coverage()
        self.assertEqual((c["total"], c["enforced"]),
                         (6, 6))
        self.assertEqual(
            c["guarantees"],
            ["declared", "coverage", "confidence",
             "cuts", "joins", "output"])

    def test_report_by_code(self):
        rep = retake.retake_report(
            retake.retake_plan(bundle()))
        self.assertEqual(rep["by_code"], {})


class HandlerTests(unittest.TestCase):
    def test_registered_in_core(self):
        self.assertIn("film.retake", core.HANDLERS)
        self.assertIn("film.retake", core.INFO)
        self.assertEqual(len(core.HANDLERS), 280)

    def test_handler_measure_mode(self):
        r = core.HANDLERS["film.retake"]({
            "film": {"name": "dua-v1"},
            "source": "dua takes 2026-12-10",
            "script": SCRIPT, "takes": make_takes(),
            "sample_rate": 8000})
        self.assertEqual(r["mode"], "measure")
        self.assertTrue(r["retake_ready"])
        self.assertEqual(r["rendered"]["sha256"],
                         PEN_GOOD_SHA)

    def test_handler_declared_mode(self):
        r = core.HANDLERS["film.retake"](bundle())
        self.assertEqual(r["mode"], "declared")
        self.assertNotIn("rendered", r)
        self.assertTrue(r["retake_ready"])

    def test_handler_needs_input(self):
        with self.assertRaises(ValueError):
            core.HANDLERS["film.retake"]({"film": {}})

    def test_demo_file_hash(self):
        with open("examples/retake_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 172)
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
