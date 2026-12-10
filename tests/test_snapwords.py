"""اختبارات بوابة film.snapwords (قصّ يلتصق بالكلمات).

كلمات إثبات القلم الحي نفسها (عشر كلمات دعاء، قصّ جيد
1.70..3.00 وتحذيري 1.70..2.60)؛ قاموسا التقرير والقصّ
وهاشاتهما معاد إنتاجها حرفيًا: الجيدة sha ‏fc99a0f9…
والتحذيرية 3854a01d… والسيئة 4 أخطاء بنفس الأكواد
والرسائل والحقائق. بلا core: الوحدة تُختبر وحدها.
"""
import copy
import hashlib
import json
import math
import unittest

from white_rose import snapwords

PEN_GOOD_SHA = ("fc99a0f971f5a3b4466e3aa04117c6d8490fa767"
                "0dbb1d6f50b671500b6b343e")
PEN_WARN_SHA = ("3854a01d44ced091fdc51a38a247a59b5d8e991c"
                "6a185b58bd6011b6663374d5")
SOURCE = {"engine": "living-pen snap-to-words trim "
                    "(own code)",
          "licence": "MIT"}


def words():
    texts = ["اللهم", "اشرح", "لي", "صدري", "ويسر",
             "لي", "أمري", "واحلل", "عقدة", "لساني"]
    return [{"word": t, "start_s": i * 0.4,
             "end_s": i * 0.4 + 0.32}
            for i, t in enumerate(texts)]


def bundle(start_s=1.70, end_s=3.00, rendered=None,
           film=None, source=None, word_list=None, **extra):
    word_list = words() if word_list is None else word_list
    source = SOURCE if source is None else source
    if rendered is None:
        rendered = snapwords.trim_snap_to_words(
            word_list, start_s, end_s, duration_s=4.2,
            source=source)
    out = {"film": ({"name": "dua-v1"} if film is None
                    else film),
           "source": source, "words": word_list,
           "start_s": start_s, "end_s": end_s,
           "duration_s": 4.2, "pad_s": 0.04,
           "max_snap_s": 0.60, "rendered": rendered,
           "status": rendered.get("status"),
           "accepted": []}
    out.update(extra)
    return out


def codes(report):
    return [f["code"] for f in report["findings"]]


def report_of(b):
    return snapwords.snapwords_report(
        snapwords.snapwords_plan(b))


class TrimTests(unittest.TestCase):
    def test_pen_good_facts(self):
        trim = snapwords.trim_snap_to_words(
            words(), 1.70, 3.00, duration_s=4.2,
            source=SOURCE)
        self.assertEqual(trim["sha256"], PEN_GOOD_SHA)
        self.assertEqual(trim["kept_count"], 4)
        self.assertEqual(trim["kept_words"],
                         ["ويسر", "لي", "أمري", "واحلل"])
        self.assertEqual(trim["kept_text"],
                         "ويسر لي أمري واحلل")
        self.assertEqual(trim["snapped_start_s"], 1.56)
        self.assertEqual(trim["snapped_end_s"], 3.16)
        self.assertEqual(trim["trim_duration_s"], 1.6)
        self.assertEqual(trim["start_shift_s"], -0.14)
        self.assertEqual(trim["end_shift_s"], 0.16)
        self.assertEqual(trim["max_abs_shift_s"], 0.16)
        self.assertEqual(trim["lead_margin_s"], 0.04)
        self.assertEqual(trim["tail_margin_s"], 0.04)
        self.assertTrue(trim["cut_through_start"])
        self.assertTrue(trim["cut_through_end"])
        self.assertEqual(trim["kept_share"], 0.4)
        self.assertEqual(trim["dropped_before"],
                         ["اللهم", "اشرح", "لي", "صدري"])
        self.assertEqual(trim["dropped_after"],
                         ["عقدة", "لساني"])

    def test_pen_warn_facts(self):
        trim = snapwords.trim_snap_to_words(
            words(), 1.70, 2.60, duration_s=4.2,
            source=SOURCE)
        self.assertEqual(trim["sha256"], PEN_WARN_SHA)
        self.assertEqual(trim["kept_count"], 3)
        self.assertEqual(trim["snapped_end_s"], 2.76)
        self.assertEqual(trim["kept_share"], 0.3)

    def test_captions_verbatim_rebased(self):
        trim = snapwords.trim_snap_to_words(
            words(), 1.70, 3.00, duration_s=4.2)
        self.assertEqual(
            trim["captions_vtt"],
            "WEBVTT\n\n00:00:00.040 --> 00:00:01.560\n"
            "ويسر <00:00:00.440> لي <00:00:00.840> أمري "
            "<00:00:01.240> واحلل\n")
        self.assertNotIn("اللهم", trim["captions_vtt"])

    def test_boundary_in_pause_moves_to_nearest_word(self):
        trim = snapwords.trim_snap_to_words(
            words(), 1.55, 2.75, duration_s=4.2)
        self.assertEqual(trim["kept_words"],
                         ["ويسر", "لي", "أمري"])
        self.assertEqual(
            (trim["snapped_start_s"], trim["snapped_end_s"]),
            (1.56, 2.76))
        self.assertFalse(trim["cut_through_start"])
        self.assertFalse(trim["cut_through_end"])

    def test_pad_clipped_by_neighbour_word(self):
        contiguous = [
            {"word": w, "start_s": i * 0.4,
             "end_s": i * 0.4 + 0.4}
            for i, w in enumerate("abcd")]
        trim = snapwords.trim_snap_to_words(
            contiguous, 0.45, 1.15, duration_s=1.6)
        self.assertEqual(trim["kept_words"], ["b", "c"])
        self.assertEqual(
            (trim["snapped_start_s"], trim["snapped_end_s"]),
            (0.4, 1.2))
        self.assertEqual(trim["lead_margin_s"], 0.0)
        self.assertEqual(trim["tail_margin_s"], 0.0)

    def test_pad_zero_and_edges(self):
        trim = snapwords.trim_snap_to_words(
            words(), 0.0, 3.92, duration_s=4.2, pad_s=0.0)
        self.assertEqual(trim["kept_count"], 10)
        self.assertEqual(trim["snapped_start_s"], 0.0)
        self.assertEqual(trim["dropped_before"], [])
        self.assertEqual(trim["dropped_after"], [])

    def test_alt_keys_text_start_end(self):
        alt = [{"text": w["word"], "start": w["start_s"],
                "end": w["end_s"]} for w in words()]
        trim = snapwords.trim_snap_to_words(
            alt, 1.70, 3.00, duration_s=4.2)
        self.assertEqual(trim["sha256"], PEN_GOOD_SHA)

    def test_png_bytes_deterministic(self):
        a = snapwords.snapwords_png_bytes(
            words(), 1.70, 3.00, 4.2)
        b = snapwords.snapwords_png_bytes(
            words(), 1.70, 3.00, 4.2)
        self.assertEqual(a, b)
        self.assertTrue(a.startswith(b"\x89PNG\r\n\x1a\n"))

    def test_too_few_and_budget_refuse(self):
        with self.assertRaises(ValueError):
            snapwords.trim_snap_to_words(words()[:2], 0, 1)
        many = [{"word": "w%d" % i, "start_s": i * 0.4,
                 "end_s": i * 0.4 + 0.3}
                for i in range(2001)]
        with self.assertRaises(ValueError):
            snapwords.trim_snap_to_words(many, 0, 1)

    def test_overlap_and_past_audio_refused(self):
        bad = words()
        bad[3]["start_s"] = 0.5
        with self.assertRaises(ValueError):
            snapwords.trim_snap_to_words(
                bad, 1.70, 3.00, duration_s=4.2)
        with self.assertRaises(ValueError):
            snapwords.trim_snap_to_words(
                words(), 1.70, 3.00, duration_s=3.0)

    def test_pad_and_max_snap_validated(self):
        with self.assertRaises(ValueError):
            snapwords.trim_snap_to_words(
                words(), 1.70, 3.00, pad_s=0.30)
        with self.assertRaises(ValueError):
            snapwords.trim_snap_to_words(
                words(), 1.70, 3.00, max_snap_s=0.01)
        with self.assertRaises(ValueError):
            snapwords.trim_snap_to_words(
                words(), 3.00, 1.70, duration_s=4.2)

    def test_snap_too_far_refused_not_guessed(self):
        sparse = [{"word": "a", "start_s": 0.0, "end_s": 0.3},
                  {"word": "b", "start_s": 2.0, "end_s": 2.3},
                  {"word": "c", "start_s": 2.4, "end_s": 2.7}]
        with self.assertRaisesRegex(ValueError, "snap too far"):
            snapwords.trim_snap_to_words(
                sparse, 1.0, 2.65, duration_s=3.0)

    def test_no_words_inside_refused(self):
        with self.assertRaisesRegex(
                ValueError, "no words inside"):
            snapwords.trim_snap_to_words(
                words(), 1.53, 1.59, duration_s=4.2)

    def test_bool_and_nonfinite_rejected(self):
        with self.assertRaises(ValueError):
            snapwords.trim_snap_to_words(
                words(), True, 3.00, duration_s=4.2)
        with self.assertRaises(ValueError):
            snapwords.trim_snap_to_words(
                words(), math.nan, 3.00, duration_s=4.2)


class GateTests(unittest.TestCase):
    def test_pen_good_ships(self):
        report = report_of(bundle())
        self.assertTrue(report["ok"])
        self.assertTrue(report["snapwords_ready"])
        self.assertTrue(report["complete"])
        self.assertTrue(report["snapwords_verified"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["facts"],
                         {"kept_count": 4,
                          "snapped_start_s": 1.56,
                          "snapped_end_s": 3.16,
                          "max_abs_shift_s": 0.16,
                          "sha256": PEN_GOOD_SHA})
        self.assertEqual(
            report["text"],
            "snapwords: 0 error(s), 0 warning(s), "
            "snapwords_ready=True — SHIPS")

    def test_pen_warn_mostly_dropped(self):
        report = report_of(bundle(end_s=2.60))
        self.assertTrue(report["ok"])
        self.assertFalse(report["snapwords_ready"])
        self.assertFalse(report["snapwords_verified"])
        self.assertTrue(report["complete"])
        self.assertEqual(codes(report),
                         ["snapwords-mostly-dropped"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_WARN_SHA)

    def test_pen_bad_four_errors(self):
        rendered = copy.deepcopy(
            snapwords.trim_snap_to_words(
                words(), 1.70, 3.00, duration_s=4.2,
                source=SOURCE))
        rendered["sha256"] = "0" * 64
        rendered["status"] = "failed"
        report = report_of(bundle(
            rendered=rendered, film={"name": ""},
            source={"engine": "borrowed trimmer",
                    "licence": "unknown"}))
        self.assertEqual(report["errors"], 4)
        self.assertEqual(codes(report), [
            "snapwords-film-undeclared",
            "snapwords-licence-unknown",
            "snapwords-rendered-mismatch",
            "snapwords-output-failed"])
        self.assertFalse(report["complete"])
        self.assertFalse(report["snapwords_ready"])

    def test_undeclared_source_and_licence(self):
        report = report_of(bundle(source={}))
        self.assertIn("snapwords-source-undeclared",
                      codes(report))
        self.assertIn("snapwords-licence-unknown",
                      codes(report))

    def test_too_few_words(self):
        report = report_of(bundle(
            word_list=words()[:2],
            rendered={"status": "completed"}))
        self.assertIn("snapwords-too-few-words",
                      codes(report))

    def test_snap_too_far_and_no_words_codes(self):
        sparse = [{"word": "a", "start_s": 0.0, "end_s": 0.3},
                  {"word": "b", "start_s": 2.0, "end_s": 2.3},
                  {"word": "c", "start_s": 2.4, "end_s": 2.7}]
        report = report_of(bundle(
            start_s=1.0, end_s=2.65, word_list=sparse,
            rendered={"status": "completed"}))
        self.assertIn("snapwords-snap-too-far", codes(report))
        report = report_of(bundle(
            start_s=1.53, end_s=1.59,
            rendered={"status": "completed"}))
        self.assertIn("snapwords-no-words", codes(report))

    def test_invalid_input_code(self):
        bad = words()
        bad[3]["start_s"] = 0.5
        report = report_of(bundle(
            word_list=bad,
            rendered={"status": "completed"}))
        self.assertIn("snapwords-invalid-input",
                      codes(report))

    def test_measured_mismatch(self):
        rendered = snapwords.trim_snap_to_words(
            words(), 1.70, 3.00, duration_s=4.2,
            source=SOURCE)
        rendered["kept_count"] = 99
        report = report_of(bundle(rendered=rendered))
        self.assertEqual(codes(report),
                         ["snapwords-measured-mismatch"])

    def test_trim_too_short(self):
        report = report_of(bundle(start_s=1.65, end_s=1.85))
        self.assertIn("snapwords-trim-too-short",
                      codes(report))
        self.assertFalse(report["ok"])

    def test_large_shift_warning(self):
        sparse = [
            {"word": w, "start_s": s, "end_s": s + 0.3}
            for w, s in (("a", 0.0), ("b", 1.0), ("c", 1.4),
                         ("d", 1.8), ("e", 2.2), ("f", 2.9))]
        b = bundle(start_s=0.55, end_s=2.45,
                   word_list=sparse)
        b["duration_s"] = 3.4
        b["rendered"] = snapwords.trim_snap_to_words(
            sparse, 0.55, 2.45, duration_s=3.4,
            source=SOURCE)
        b["status"] = "completed"
        report = report_of(b)
        self.assertEqual(codes(report),
                         ["snapwords-large-shift"])
        self.assertTrue(report["ok"])
        self.assertFalse(report["snapwords_ready"])

    def test_tight_margin_warning(self):
        contiguous = [
            {"word": w, "start_s": i * 0.4,
             "end_s": i * 0.4 + 0.4}
            for i, w in enumerate("abcd")]
        b = bundle(start_s=0.45, end_s=1.15,
                   word_list=contiguous)
        b["duration_s"] = 1.6
        b["rendered"] = snapwords.trim_snap_to_words(
            contiguous, 0.45, 1.15, duration_s=1.6,
            source=SOURCE)
        b["status"] = "completed"
        report = report_of(b)
        self.assertEqual(codes(report),
                         ["snapwords-tight-margin"])

    def test_status_unknown(self):
        report = report_of(bundle(status="running"))
        self.assertIn("snapwords-status-unknown",
                      codes(report))

    def test_accepted_waiver_keeps_unverified(self):
        report = report_of(bundle(
            end_s=2.60,
            accepted=[{"code": "snapwords-mostly-dropped",
                       "reason": "most of take meant to go"}]))
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["waived"],
                         ["snapwords-mostly-dropped"])
        self.assertTrue(report["ok"])
        self.assertFalse(report["snapwords_verified"])
        self.assertFalse(report["snapwords_ready"])

    def test_accepted_needs_reason_and_real_code(self):
        report = report_of(bundle(
            end_s=2.60,
            accepted=[{"code": "snapwords-mostly-dropped",
                       "reason": ""},
                      {"code": "snapwords-nope",
                       "reason": "x"}]))
        self.assertIn("snapwords-accept-no-reason",
                      codes(report))
        self.assertIn("snapwords-accept-unknown-code",
                      codes(report))

    def test_coverage_six_guarantees(self):
        cov = snapwords.snapwords_coverage()
        self.assertEqual(cov["total"], 6)
        self.assertEqual(cov["enforced"], 6)
        self.assertEqual(cov["guarantees"],
                         ["declared", "words", "snap",
                          "margins", "captions", "output"])

    def test_plan_and_check_reject_bad_shape(self):
        with self.assertRaises(ValueError):
            snapwords.snapwords_plan("nope")
        with self.assertRaises(ValueError):
            snapwords.snapwords_check({"kind": "other"})


class HandlerTests(unittest.TestCase):
    def test_handlers_and_info_declared(self):
        self.assertEqual(snapwords.CAPABILITY,
                         "film.snapwords")
        self.assertIn("film.snapwords", snapwords.HANDLERS)
        self.assertIn("film.snapwords", snapwords.INFO)

    def test_handler_measure_mode(self):
        r = snapwords.HANDLERS["film.snapwords"]({
            "film": {"name": "dua-v1"}, "source": SOURCE,
            "words": words(), "start_s": 1.70,
            "end_s": 3.00, "duration_s": 4.2})
        self.assertEqual(r["mode"], "measure")
        self.assertEqual(r["capability"], "film.snapwords")
        self.assertTrue(r["snapwords_ready"])
        self.assertEqual(r["rendered"]["sha256"],
                         PEN_GOOD_SHA)

    def test_handler_declared_mode(self):
        r = snapwords.HANDLERS["film.snapwords"](bundle())
        self.assertEqual(r["mode"], "declared")
        self.assertNotIn("rendered", r)
        self.assertTrue(r["snapwords_ready"])

    def test_handler_needs_input(self):
        with self.assertRaises(ValueError):
            snapwords.HANDLERS["film.snapwords"](
                {"film": {}})

    def test_demo_file_hash(self):
        with open("examples/snapwords_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 182)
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
        self.assertTrue(
            demo["snapwords_success"]["snapwords_ready"])
        self.assertEqual(
            demo["snapwords_failure"]["errors"], 4)
        self.assertEqual(
            demo["snapwords_warnings"]["warnings"], 1)


if __name__ == "__main__":
    unittest.main()
