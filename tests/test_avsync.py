"""اختبارات بوابة avsync (film.avsync).

الحالة الجيدة والتحذيرية والسيئة بأرقام مرجع القلم
حرفيًا (دلتا 90189f7 حتى 50a4f67): الجيدة 6 أزواج/
وسيط 13.5ms/انجراف 0.1429/باقٍ 4.5 وهاش 0e08af91،
التحذيرية وسيط 57.5 وانجراف 5.0 وهاش 8ce86c80
وتحذيران، والسيئة 7 أخطاء+تحذير بنفس الأكواد
والرسائل والحقائق.
"""

import copy
import hashlib
import json
import unittest

from white_rose import avsync, core
from white_rose.avsync import av_sync_measure

PICTURE = [0.5, 1.5, 2.5, 3.5, 4.5, 5.5]
GOOD_ONSETS = [p + o / 1000.0 for p, o in zip(
    PICTURE, [12, 18, 9, 15, 11, 16])]
WARN_ONSETS = [p + o / 1000.0 for p, o in zip(
    PICTURE, [45, 50, 55, 60, 65, 70])]
PEN_GOOD_SHA = ("0e08af91a746164fbf1b731a26f144cef91ae23"
                "e031e1dbac071bf2a1d6ea5e1")
PEN_WARN_SHA = ("8ce86c8085707801b49efdff88340b37fe8d4b557"
                "cfe4c5cbba01e9c9e092cdb")


def bundle(onsets=None, changes=None, measured=None,
           film=None, source=None, duration=6.0,
           window=None, status=None):
    changes = PICTURE if changes is None else changes
    onsets = GOOD_ONSETS if onsets is None else onsets
    if measured is None:
        measured = av_sync_measure(
            onsets, changes, duration,
            window or avsync.AVSYNC_PAIR_WINDOW_MS)
    b = {"film": ({"name": "dua-reel-v3"}
                  if film is None else film),
         "source": ("onset+cut detector v1"
                    if source is None else source),
         "audio_onsets": onsets,
         "picture_changes": changes,
         "duration_s": duration,
         "measured": measured,
         "status": status or measured.get("status"),
         "accepted": []}
    if window is not None:
        b["max_pair_ms"] = window
    return b


def bad_bundle():
    changes = [0.5, 1.5, 2.5]
    onsets = [0.65, 1.65, 2.65, 4.0, 4.5, 5.0]
    measured = copy.deepcopy(av_sync_measure(
        onsets, changes, None))
    measured["pairs"] = []
    measured["sha256"] = "0" * 64
    measured["status"] = "failed"
    return bundle(onsets=onsets, changes=changes,
                  measured=measured, film={"name": ""},
                  source="", duration=None)


def codes(result):
    return [f["code"] for f in result["findings"]]


class MeasureTests(unittest.TestCase):
    def test_good_matches_pen_reference(self):
        m = av_sync_measure(GOOD_ONSETS, PICTURE, 6.0)
        self.assertEqual(m["pair_count"], 6)
        self.assertEqual(m["median_offset_ms"], 13.5)
        self.assertEqual(m["mean_offset_ms"], 13.5)
        self.assertEqual(m["drift_ms_per_s"], 0.1429)
        self.assertEqual(m["residual_max_ms"], 4.5)
        self.assertEqual(m["max_abs_offset_ms"], 18.0)
        self.assertEqual(m["unmatched_share"], 0.0)
        self.assertEqual(m["correction_shift_s"], -0.0135)
        self.assertEqual(m["sha256"], PEN_GOOD_SHA)

    def test_warn_matches_pen_reference(self):
        m = av_sync_measure(WARN_ONSETS, PICTURE, 6.0)
        self.assertEqual(m["median_offset_ms"], 57.5)
        self.assertEqual(m["drift_ms_per_s"], 5.0)
        self.assertEqual(m["residual_max_ms"], 12.5)
        self.assertEqual(m["correction_shift_s"], -0.0575)
        self.assertEqual(m["sha256"], PEN_WARN_SHA)

    def test_bad_derived_facts(self):
        m = av_sync_measure(
            [0.65, 1.65, 2.65, 4.0, 4.5, 5.0],
            [0.5, 1.5, 2.5], None)
        self.assertEqual(m["pair_count"], 3)
        self.assertEqual(m["median_offset_ms"], 150.0)
        self.assertEqual(m["drift_ms_per_s"], 0.0)
        self.assertEqual(m["unmatched_share"], 0.333333)
        self.assertEqual(len(m["unmatched_audio"]), 3)
        self.assertEqual(m["unmatched_picture"], [])

    def test_pairs_exact_and_sorted(self):
        m = av_sync_measure(
            list(reversed(GOOD_ONSETS)),
            list(reversed(PICTURE)), 6.0)
        self.assertEqual(
            [p["offset_ms"] for p in m["pairs"]],
            [12.0, 18.0, 9.0, 15.0, 11.0, 16.0])
        self.assertEqual(m["sha256"], PEN_GOOD_SHA)

    def test_global_greedy_no_stealing(self):
        # زوجة قريبة لا تسرق الشريك الوحيد لأخرى أبعد:
        # الصورة 1.0 شريكها الوحيد 1.20 (200ms)، والصورة
        # 1.30 أقرب لبداية أخرى 1.31.
        m = av_sync_measure([1.20, 1.31], [1.0, 1.30], 2.0)
        self.assertEqual(m["pair_count"], 2)
        self.assertEqual(
            [(p["picture_t"], p["audio_t"])
             for p in m["pairs"]],
            [(1.0, 1.2), (1.3, 1.31)])

    def test_labels_and_dict_events(self):
        m = av_sync_measure(
            [{"t": 0.51, "label": "word"},
             (1.52, "beat"), 2.49],
            [(0.5, "cut"), {"time": 1.5}, 2.5], 3.0)
        self.assertEqual(m["pair_count"], 3)
        self.assertEqual(m["pairs"][0]["audio_label"],
                         "word")
        self.assertEqual(m["pairs"][0]["picture_label"],
                         "cut")
        self.assertEqual(m["median_offset_ms"], 10.0)

    def test_no_pairs_none_stats(self):
        m = av_sync_measure([5.0], [0.5], 6.0)
        self.assertEqual(m["pair_count"], 0)
        self.assertIsNone(m["median_offset_ms"])
        self.assertIsNone(m["drift_ms_per_s"])
        self.assertIsNone(m["correction_shift_s"])
        self.assertEqual(m["unmatched_share"], 1.0)

    def test_window_limits_pairing(self):
        m = av_sync_measure([0.8], [0.5], 6.0,
                            max_pair_ms=100)
        self.assertEqual(m["pair_count"], 0)
        m = av_sync_measure([0.79], [0.5], 6.0,
                            max_pair_ms=300)
        self.assertEqual(m["pair_count"], 1)
        self.assertEqual(m["median_offset_ms"], 290.0)

    def test_early_sound_negative(self):
        m = av_sync_measure([0.48, 1.48, 2.48],
                            [0.5, 1.5, 2.5], 3.0)
        self.assertEqual(m["median_offset_ms"], -20.0)
        self.assertEqual(m["correction_shift_s"], 0.02)

    def test_invalid_inputs_raise(self):
        for args in [([], [0.5], 6.0), ([0.5], [], 6.0),
                     ([-0.1], [0.5], 6.0),
                     ([7.0], [0.5], 6.0),
                     ([0.5], [0.5], 0),
                     ([0.5], [0.5], -1)]:
            with self.assertRaises(ValueError):
                av_sync_measure(*args)
        with self.assertRaises(ValueError):
            av_sync_measure([0.5], [0.5], 6.0,
                            max_pair_ms=0)
        with self.assertRaises(ValueError):
            av_sync_measure([0.5], [0.5], 6.0,
                            max_pair_ms=1001)


class GateTests(unittest.TestCase):
    def test_good_gate_ships(self):
        r = avsync.avsync_check(
            avsync.avsync_plan(bundle()))
        self.assertTrue(r["ok"] and r["avsync_ready"]
                        and r["complete"]
                        and r["avsync_verified"])
        self.assertEqual((r["errors"], r["warnings"]),
                         (0, 0))
        self.assertEqual(r["facts"]["sha256"],
                         PEN_GOOD_SHA)
        self.assertEqual(r["facts"]["pair_count"], 6)

    def test_warn_gate_two_warnings(self):
        r = avsync.avsync_check(avsync.avsync_plan(
            bundle(onsets=WARN_ONSETS)))
        self.assertTrue(r["ok"])
        self.assertFalse(r["avsync_ready"])
        self.assertEqual((r["errors"], r["warnings"]),
                         (0, 2))
        self.assertEqual(codes(r), [
            "avsync-offset-noticeable",
            "avsync-drift-noticeable"])
        self.assertEqual(r["facts"]["sha256"],
                         PEN_WARN_SHA)

    def test_bad_gate_seven_errors_one_warning_exact(self):
        r = avsync.avsync_check(
            avsync.avsync_plan(bad_bundle()))
        self.assertEqual((r["errors"], r["warnings"]),
                         (7, 1))
        self.assertFalse(r["ok"] or r["complete"]
                         or r["avsync_ready"])
        self.assertEqual(codes(r), [
            "avsync-film-undeclared",
            "avsync-source-undeclared",
            "avsync-duration-undeclared",
            "avsync-measured-mismatch",
            "avsync-offset-large",
            "avsync-many-unmatched",
            "avsync-sha-mismatch",
            "avsync-output-failed"])
        self.assertEqual(r["facts"]["pair_count"], 3)
        self.assertEqual(r["facts"]["median_offset_ms"],
                         150.0)
        self.assertEqual(r["facts"]["unmatched_share"],
                         0.333333)
        msgs = [f["message"] for f in r["findings"]]
        self.assertIn(
            "median offset 150.0ms (sound late); "
            "shift audio by -0.150s", msgs)

    def test_undeclared_events(self):
        b = bundle()
        b["audio_onsets"] = []
        b["picture_changes"] = []
        r = avsync.avsync_check(avsync.avsync_plan(b))
        self.assertIn("avsync-onsets-undeclared",
                      codes(r))
        self.assertIn("avsync-changes-undeclared",
                      codes(r))

    def test_invalid_input_past_duration(self):
        r = avsync.avsync_check(avsync.avsync_plan(
            bundle(onsets=[7.0, 1.51, 2.51],
                   measured={"status": "completed"})))
        self.assertIn("avsync-invalid-input", codes(r))

    def test_window_loose_warning(self):
        r = avsync.avsync_check(avsync.avsync_plan(
            bundle(window=400)))
        self.assertIn("avsync-window-loose", codes(r))
        self.assertTrue(r["ok"])
        self.assertFalse(r["avsync_ready"])

    def test_too_few_pairs(self):
        r = avsync.avsync_check(avsync.avsync_plan(
            bundle(onsets=[0.51, 1.51],
                   changes=[0.5, 1.5])))
        self.assertIn("avsync-too-few-pairs", codes(r))

    def test_residual_large_and_noticeable(self):
        onsets = [0.51, 1.51, 2.51, 3.51, 4.51, 5.65]
        r = avsync.avsync_check(avsync.avsync_plan(
            bundle(onsets=onsets)))
        self.assertIn("avsync-residual-large", codes(r))
        onsets = [0.51, 1.51, 2.51, 3.51, 4.51, 5.61]
        r = avsync.avsync_check(avsync.avsync_plan(
            bundle(onsets=onsets)))
        self.assertIn("avsync-residual-noticeable",
                      codes(r))

    def test_drift_large_error(self):
        onsets = [p + o / 1000.0 for p, o in zip(
            PICTURE, [0, 10, 20, 30, 40, 50])]
        r = avsync.avsync_check(avsync.avsync_plan(
            bundle(onsets=onsets)))
        self.assertIn("avsync-drift-large", codes(r))
        self.assertFalse(r["ok"])

    def test_mostly_unmatched_error(self):
        r = avsync.avsync_check(avsync.avsync_plan(
            bundle(onsets=[0.51, 1.51, 3.9, 4.9, 5.9,
                           5.95],
                   changes=[0.5, 1.5, 2.5])))
        self.assertIn("avsync-mostly-unmatched",
                      codes(r))

    def test_measured_tamper_detected(self):
        m = av_sync_measure(GOOD_ONSETS, PICTURE, 6.0)
        m = copy.deepcopy(m)
        m["median_offset_ms"] = 0.0
        r = avsync.avsync_check(avsync.avsync_plan(
            bundle(measured=m)))
        self.assertIn("avsync-measured-mismatch",
                      codes(r))

    def test_status_unknown(self):
        r = avsync.avsync_check(avsync.avsync_plan(
            bundle(status="running")))
        self.assertIn("avsync-status-unknown", codes(r))

    def test_source_dict_form(self):
        b = bundle()
        b["source"] = {"label": "detector v1",
                       "audio_onsets": b.pop("audio_onsets"),
                       "picture_changes":
                           b.pop("picture_changes"),
                       "duration_s": b.pop("duration_s")}
        r = avsync.avsync_check(avsync.avsync_plan(b))
        self.assertEqual(r["errors"], 0)

    def test_accepted_waiver_rules(self):
        b = bundle(onsets=WARN_ONSETS)
        b["accepted"] = [
            {"code": "avsync-offset-noticeable",
             "reason": "checked by ear"},
            {"code": "avsync-drift-noticeable",
             "reason": ""},
            {"code": "avsync-nope", "reason": "x"}]
        r = avsync.avsync_check(avsync.avsync_plan(b))
        self.assertEqual(r["waived"],
                         ["avsync-offset-noticeable"])
        self.assertIn("avsync-accept-no-reason", codes(r))
        self.assertIn("avsync-accept-unknown-code",
                      codes(r))
        self.assertFalse(r["avsync_ready"])

    def test_check_rejects_non_plan(self):
        with self.assertRaises(ValueError):
            avsync.avsync_check({"kind": "other"})
        with self.assertRaises(ValueError):
            avsync.avsync_plan("nope")

    def test_coverage_six_guarantees(self):
        c = avsync.avsync_coverage()
        self.assertEqual((c["total"], c["enforced"]),
                         (6, 6))
        self.assertEqual(
            c["guarantees"],
            ["declared", "pairs", "offset", "drift",
             "unmatched", "output"])

    def test_report_and_text(self):
        plan = avsync.avsync_plan(bundle())
        rep = avsync.avsync_report(plan)
        self.assertEqual(rep["by_code"], {})
        self.assertIn("SHIPS", rep["text"])
        bad = avsync.avsync_report(
            avsync.avsync_plan(bad_bundle()))
        self.assertIn("BLOCKED", bad["text"])
        self.assertEqual(
            bad["by_code"]["avsync-offset-large"], 1)


class HandlerTests(unittest.TestCase):
    def test_registered_in_core(self):
        self.assertIn("film.avsync", core.HANDLERS)
        self.assertIn("film.avsync", core.INFO)
        self.assertEqual(len(core.HANDLERS), 345)

    def test_handler_measure_mode(self):
        r = core.HANDLERS["film.avsync"]({
            "film": {"name": "dua-reel-v3"},
            "source": "onset+cut detector v1",
            "audio_onsets": GOOD_ONSETS,
            "picture_changes": PICTURE,
            "duration_s": 6.0})
        self.assertEqual(r["mode"], "measure")
        self.assertTrue(r["avsync_ready"])
        self.assertEqual(r["measured"]["sha256"],
                         PEN_GOOD_SHA)

    def test_handler_declared_mode(self):
        r = core.HANDLERS["film.avsync"](bundle())
        self.assertEqual(r["mode"], "declared")
        self.assertNotIn("measured", r)

    def test_handler_needs_input(self):
        with self.assertRaises(ValueError):
            core.HANDLERS["film.avsync"]({"film": {}})

    def test_demo_file_hash(self):
        with open("examples/avsync_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 168)
        body = {k: v for k, v in demo.items()
                if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
            separators=(",", ":")).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(
            demo["sample_application"]["sha256"],
            PEN_GOOD_SHA)


if __name__ == "__main__":
    unittest.main()
