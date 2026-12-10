"""اختبارات بوابة film.fusealign (محاذاة الحضور/الموضوع).

كلمات إثبات القلم الحي نفسها (دعاء 10 كلمات على 4.2 ث:
واحلل حضورها 0.04 فغير موضوعة، والتحذيرية عقدة أيضًا
0.03)؛ التجميع وهاشاته وVTT معاد إنتاجها حرفيًا:
الجيدة sha ‏cf095741… والتحذيرية 3975bfa5… والسيئة
4 أخطاء بنفس الأكواد والرسائل والحقائق.
"""
import copy
import hashlib
import json
import unittest

from white_rose import fusealign

PEN_GOOD_SHA = ("cf0957419fcf0cd58b074a18d04240f3b8c6164d"
                "12265f66a99e103a7844a801")
PEN_WARN_SHA = ("3975bfa5b99a8aa4ac047b3ac5330d55dcc85b073"
                "68aeadef2cb026cfc949ed2")
SOURCE = {"engine": "living-pen presence aligner (own code)",
          "licence": "Apache-2.0"}
TEXTS = ["اللهم", "اشرح", "لي", "صدري", "ويسر",
         "لي", "أمري", "واحلل", "عقدة", "لساني"]
GOOD_PRESENCES = [0.97, 0.93, 0.90, 0.95, 0.88,
                  0.91, 0.94, 0.04, 0.86, 0.92]
WARN_PRESENCES = [0.97, 0.93, 0.90, 0.95, 0.88,
                  0.91, 0.94, 0.04, 0.03, 0.92]


def words(presences=None):
    presences = GOOD_PRESENCES if presences is None \
        else presences
    return [{"word": text, "start_s": i * 0.4,
             "end_s": i * 0.4 + 0.32, "presence": p}
            for i, (text, p) in enumerate(
                zip(TEXTS, presences))]


def bundle(words_=None, rendered=None, film=None,
           source=None, **extra):
    words_ = words() if words_ is None else words_
    source = SOURCE if source is None else source
    if rendered is None:
        rendered = fusealign.presence_align_compile(
            words_, 4.2, source=source)
    out = {"film": ({"name": "dua-v1"} if film is None
                    else film),
           "source": source, "words": words_,
           "duration_s": 4.2, "threshold": 0.10,
           "rendered": rendered,
           "status": rendered.get("status"),
           "accepted": []}
    out.update(extra)
    return out


def codes(report):
    return [f["code"] for f in report["findings"]]


class CompileTests(unittest.TestCase):
    def test_pen_good_facts_and_vtt(self):
        out = fusealign.presence_align_compile(
            words(), 4.2, source=SOURCE)
        self.assertEqual(out["sha256"], PEN_GOOD_SHA)
        self.assertEqual(out["word_count"], 10)
        self.assertEqual(out["placed_count"], 9)
        self.assertEqual(out["unplaced_count"], 1)
        self.assertEqual(out["unplaced_share"], 0.1)
        self.assertEqual(out["unplaced_words"], ["واحلل"])
        self.assertEqual(out["longest_unplaced_run"], 1)
        self.assertEqual(out["borderline_words"], [])
        self.assertEqual(out["mean_presence_placed"], 0.9178)
        self.assertEqual(out["mean_presence_unplaced"], 0.04)
        self.assertEqual(out["caption_word_count"], 9)
        self.assertEqual(
            out["captions_vtt"],
            "WEBVTT\n\n00:00:00.000 --> 00:00:02.320\n"
            "اللهم <00:00:00.400> اشرح <00:00:00.800> لي "
            "<00:00:01.200> صدري <00:00:01.600> ويسر "
            "<00:00:02.000> لي\n\n"
            "00:00:02.400 --> 00:00:03.920\n"
            "أمري <00:00:03.200> عقدة <00:00:03.600> "
            "لساني\n")

    def test_pen_warn_facts(self):
        out = fusealign.presence_align_compile(
            words(WARN_PRESENCES), 4.2, source=SOURCE)
        self.assertEqual(out["sha256"], PEN_WARN_SHA)
        self.assertEqual(out["placed_count"], 8)
        self.assertEqual(out["unplaced_words"],
                         ["واحلل", "عقدة"])
        self.assertEqual(out["unplaced_share"], 0.2)
        self.assertEqual(out["longest_unplaced_run"], 2)
        self.assertEqual(out["mean_presence_placed"], 0.925)
        self.assertEqual(out["mean_presence_unplaced"], 0.035)
        self.assertNotIn("واحلل", out["captions_vtt"])
        self.assertNotIn("عقدة", out["captions_vtt"])

    def test_unplaced_timing_discarded_estimated_only(self):
        out = fusealign.presence_align_compile(
            words(), 4.2, source=SOURCE)
        rec = [r for r in out["records"]
               if not r["placed"]][0]
        self.assertIsNone(rec["start_s"])
        self.assertIsNone(rec["end_s"])
        self.assertTrue(rec["estimated"])
        self.assertEqual(rec["estimated_start_s"], 2.72)
        self.assertEqual(rec["estimated_end_s"], 3.2)

    def test_warn_run_window_split_evenly(self):
        out = fusealign.presence_align_compile(
            words(WARN_PRESENCES), 4.2, source=SOURCE)
        est = [(r["estimated_start_s"],
                r["estimated_end_s"])
               for r in out["records"] if not r["placed"]]
        self.assertEqual(est, [(2.72, 3.16), (3.16, 3.6)])

    def test_all_placed(self):
        out = fusealign.presence_align_compile(
            words([0.9] * 10), 4.2, source=SOURCE)
        self.assertEqual(out["unplaced_count"], 0)
        self.assertEqual(out["unplaced_share"], 0.0)
        self.assertIsNone(out["mean_presence_unplaced"])
        self.assertEqual(out["caption_word_count"], 10)

    def test_leading_trailing_unplaced_use_audio_edges(self):
        presences = [0.01] + [0.9] * 8 + [0.02]
        out = fusealign.presence_align_compile(
            words(presences), 4.2, source=SOURCE)
        first, last = out["records"][0], out["records"][-1]
        self.assertEqual(
            (first["estimated_start_s"],
             first["estimated_end_s"]), (0.0, 0.4))
        self.assertEqual(
            (last["estimated_start_s"],
             last["estimated_end_s"]), (3.52, 4.2))

    def test_threshold_boundary_and_borderline(self):
        presences = [0.10, 0.14, 0.05] + [0.9] * 7
        out = fusealign.presence_align_compile(
            words(presences), 4.2, source=SOURCE)
        self.assertTrue(out["records"][0]["placed"])
        self.assertFalse(out["records"][2]["placed"])
        self.assertEqual(out["borderline_words"],
                         ["اللهم", "اشرح", "لي"])

    def test_alias_keys(self):
        raw = [{"text": t, "start": i * 0.4,
                "end": i * 0.4 + 0.32, "presence": p}
               for i, (t, p) in enumerate(
                   zip(TEXTS, GOOD_PRESENCES))]
        out = fusealign.presence_align_compile(
            raw, 4.2, source=SOURCE)
        self.assertEqual(out["sha256"], PEN_GOOD_SHA)

    def test_presence_refused(self):
        for bad in (1.5, -0.1, None, True, "0.9"):
            raw = words()
            raw[0]["presence"] = bad
            with self.assertRaises(ValueError):
                fusealign.presence_align_compile(
                    raw, 4.2, source=SOURCE)

    def test_placed_overlap_and_order_refused(self):
        raw = words()
        raw[1]["start_s"] = 0.1
        with self.assertRaises(ValueError):
            fusealign.presence_align_compile(
                raw, 4.2, source=SOURCE)

    def test_placed_past_audio_and_frame_tolerance(self):
        raw = words()
        raw[9]["end_s"] = 4.24
        out = fusealign.presence_align_compile(
            raw, 4.2, source=SOURCE)
        self.assertEqual(out["records"][9]["end_s"], 4.24)
        raw[9]["end_s"] = 4.3
        with self.assertRaises(ValueError):
            fusealign.presence_align_compile(
                raw, 4.2, source=SOURCE)

    def test_placed_bad_span_refused(self):
        for start, end in ((-0.1, 0.32), (0.32, 0.32),
                           (0.4, 0.32)):
            raw = words()
            raw[0]["start_s"], raw[0]["end_s"] = start, end
            with self.assertRaises(ValueError):
                fusealign.presence_align_compile(
                    raw, 4.2, source=SOURCE)

    def test_none_placed_refused(self):
        with self.assertRaises(ValueError):
            fusealign.presence_align_compile(
                words([0.01] * 10), 4.2, source=SOURCE)

    def test_budgets_and_params_refused(self):
        with self.assertRaises(ValueError):
            fusealign.presence_align_compile(
                words()[:2], 4.2, source=SOURCE)
        with self.assertRaises(ValueError):
            fusealign.presence_align_compile(
                words() * 201, 4.2, source=SOURCE)
        for duration, threshold in ((0, 0.1), (-1, 0.1),
                                    (4.2, 0), (4.2, 0.5),
                                    ("4.2", 0.1)):
            with self.assertRaises(ValueError):
                fusealign.presence_align_compile(
                    words(), duration, threshold=threshold,
                    source=SOURCE)
        raw = words()
        raw[0] = "اللهم"
        with self.assertRaises(ValueError):
            fusealign.presence_align_compile(
                raw, 4.2, source=SOURCE)
        raw = words()
        raw[0]["word"] = "  "
        with self.assertRaises(ValueError):
            fusealign.presence_align_compile(
                raw, 4.2, source=SOURCE)

    def test_png_bytes_deterministic(self):
        a = fusealign.presence_png_bytes(
            words(), 4.2, source=SOURCE)
        b = fusealign.presence_png_bytes(
            words(), 4.2, source=SOURCE)
        self.assertEqual(a, b)
        self.assertTrue(a.startswith(b"\x89PNG\r\n\x1a\n"))


class GateTests(unittest.TestCase):
    def test_pen_good_ships(self):
        report = fusealign.fusealign_report(
            fusealign.fusealign_plan(bundle()))
        self.assertTrue(report["ok"])
        self.assertTrue(report["fusealign_ready"])
        self.assertTrue(report["complete"])
        self.assertTrue(report["fusealign_verified"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_GOOD_SHA)
        self.assertEqual(
            report["text"],
            "fusealign: 0 error(s), 0 warning(s), "
            "fusealign_ready=True — SHIPS")

    def test_pen_warn_two_warnings(self):
        report = fusealign.fusealign_report(
            fusealign.fusealign_plan(
                bundle(words_=words(WARN_PRESENCES))))
        self.assertTrue(report["ok"])
        self.assertFalse(report["fusealign_ready"])
        self.assertTrue(report["complete"])
        self.assertFalse(report["fusealign_verified"])
        self.assertEqual(codes(report), [
            "fusealign-unplaced-share",
            "fusealign-unplaced-run"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_WARN_SHA)
        self.assertEqual(
            report["text"],
            "fusealign: 0 error(s), 2 warning(s), "
            "fusealign_ready=False — SHIPS\n"
            "[fusealign-unplaced-share] 20% of script "
            "words were not heard\n"
            "[fusealign-unplaced-run] 2 consecutive "
            "words not heard")

    def test_pen_bad_four_errors(self):
        rendered = copy.deepcopy(
            fusealign.presence_align_compile(
                words(), 4.2, source=SOURCE))
        rendered["sha256"] = "0" * 64
        rendered["status"] = "failed"
        report = fusealign.fusealign_report(
            fusealign.fusealign_plan(bundle(
                rendered=rendered, film={"name": ""},
                source={"engine": "borrowed aligner",
                        "licence": "unknown"})))
        self.assertEqual(report["errors"], 4)
        self.assertEqual(codes(report), [
            "fusealign-film-undeclared",
            "fusealign-licence-unknown",
            "fusealign-rendered-mismatch",
            "fusealign-output-failed"])
        self.assertFalse(report["complete"])
        self.assertFalse(report["fusealign_ready"])

    def test_undeclared_source_and_licence(self):
        report = fusealign.fusealign_report(
            fusealign.fusealign_plan(bundle(source={})))
        self.assertIn("fusealign-source-undeclared",
                      codes(report))
        self.assertIn("fusealign-licence-unknown",
                      codes(report))

    def test_too_few_words_and_threshold_insane(self):
        report = fusealign.fusealign_report(
            fusealign.fusealign_plan(bundle(
                words_=words()[:2],
                rendered={"status": "completed"})))
        self.assertIn("fusealign-too-few-words",
                      codes(report))
        for threshold in (0.01, 0.5, True, "0.1"):
            report = fusealign.fusealign_report(
                fusealign.fusealign_plan(
                    bundle(threshold=threshold)))
            self.assertIn("fusealign-threshold-insane",
                          codes(report))

    def test_invalid_input_codes(self):
        raw = words()
        raw[0]["presence"] = 2.0
        report = fusealign.fusealign_report(
            fusealign.fusealign_plan(bundle(
                words_=raw,
                rendered={"status": "completed"})))
        self.assertIn("fusealign-presence-invalid",
                      codes(report))
        report = fusealign.fusealign_report(
            fusealign.fusealign_plan(bundle(
                words_=words([0.01] * 10),
                rendered={"status": "completed"})))
        self.assertIn("fusealign-none-placed", codes(report))
        raw = words()
        raw[1]["start_s"] = 0.1
        report = fusealign.fusealign_report(
            fusealign.fusealign_plan(bundle(
                words_=raw,
                rendered={"status": "completed"})))
        self.assertIn("fusealign-placed-invalid",
                      codes(report))

    def test_measured_mismatch(self):
        rendered = fusealign.presence_align_compile(
            words(), 4.2, source=SOURCE)
        rendered["captions_vtt"] = "WEBVTT\n"
        report = fusealign.fusealign_report(
            fusealign.fusealign_plan(
                bundle(rendered=rendered)))
        self.assertIn("fusealign-measured-mismatch",
                      codes(report))

    def test_unplaced_share_error(self):
        presences = [0.01, 0.9, 0.02, 0.9, 0.03,
                     0.9, 0.9, 0.9, 0.9, 0.9]
        report = fusealign.fusealign_report(
            fusealign.fusealign_plan(
                bundle(words_=words(presences))))
        share = [f for f in report["findings"]
                 if f["code"] == "fusealign-unplaced-share"]
        self.assertEqual(share[0]["severity"], "error")
        self.assertFalse(report["complete"])

    def test_unplaced_run_error(self):
        presences = [0.9] * 6 + [0.01, 0.02, 0.03, 0.04]
        report = fusealign.fusealign_report(
            fusealign.fusealign_plan(
                bundle(words_=words(presences))))
        run = [f for f in report["findings"]
               if f["code"] == "fusealign-unplaced-run"]
        self.assertEqual(run[0]["severity"], "error")
        self.assertEqual(run[0]["message"],
                         "4 consecutive words not heard")

    def test_borderline_warning(self):
        presences = [0.12, 0.13] + [0.95] * 8
        report = fusealign.fusealign_report(
            fusealign.fusealign_plan(
                bundle(words_=words(presences))))
        self.assertEqual(codes(report),
                         ["fusealign-borderline"])
        self.assertTrue(report["ok"])
        self.assertFalse(report["fusealign_verified"])

    def test_presence_weak_warning(self):
        report = fusealign.fusealign_report(
            fusealign.fusealign_plan(
                bundle(words_=words([0.5] * 10))))
        self.assertEqual(codes(report),
                         ["fusealign-presence-weak"])

    def test_status_unknown(self):
        report = fusealign.fusealign_report(
            fusealign.fusealign_plan(
                bundle(status="running")))
        self.assertIn("fusealign-status-unknown",
                      codes(report))

    def test_accepted_waiver_keeps_unverified(self):
        report = fusealign.fusealign_report(
            fusealign.fusealign_plan(bundle(
                words_=words(WARN_PRESENCES),
                accepted=[
                    {"code": "fusealign-unplaced-share",
                     "reason": "script checked by ear"},
                    {"code": "fusealign-unplaced-run",
                     "reason": "phrase checked by ear"}])))
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["waived"], [
            "fusealign-unplaced-share",
            "fusealign-unplaced-run"])
        self.assertFalse(report["fusealign_verified"])
        self.assertFalse(report["fusealign_ready"])

    def test_accepted_needs_reason_and_real_code(self):
        report = fusealign.fusealign_report(
            fusealign.fusealign_plan(bundle(
                words_=words(WARN_PRESENCES),
                accepted=[
                    {"code": "fusealign-unplaced-share",
                     "reason": ""},
                    {"code": "fusealign-nope",
                     "reason": "x"}])))
        self.assertIn("fusealign-accept-no-reason",
                      codes(report))
        self.assertIn("fusealign-accept-unknown-code",
                      codes(report))

    def test_coverage_six_guarantees(self):
        cov = fusealign.fusealign_coverage()
        self.assertEqual(cov["total"], 6)
        self.assertEqual(cov["enforced"], 6)
        self.assertEqual(cov["guarantees"], [
            "declared", "presence", "placed", "unplaced",
            "captions", "output"])
        self.assertTrue(all(
            p["status"] == "covered"
            for p in cov["pipeline"]))

    def test_plan_and_check_reject_non_plan(self):
        with self.assertRaises(ValueError):
            fusealign.fusealign_plan("nope")
        with self.assertRaises(ValueError):
            fusealign.fusealign_check({"kind": "other"})


class HandlerTests(unittest.TestCase):
    def test_handler_measure_mode(self):
        r = fusealign.HANDLERS["film.fusealign"]({
            "film": {"name": "dua-v1"}, "source": SOURCE,
            "words": words(), "duration_s": 4.2})
        self.assertEqual(r["mode"], "measure")
        self.assertEqual(r["capability"], "film.fusealign")
        self.assertTrue(r["fusealign_ready"])
        self.assertEqual(r["rendered"]["sha256"],
                         PEN_GOOD_SHA)

    def test_handler_declared_mode(self):
        r = fusealign.HANDLERS["film.fusealign"](bundle())
        self.assertEqual(r["mode"], "declared")
        self.assertNotIn("rendered", r)
        self.assertTrue(r["fusealign_ready"])
        self.assertIn("film.fusealign", fusealign.INFO)

    def test_handler_needs_input(self):
        with self.assertRaises(ValueError):
            fusealign.HANDLERS["film.fusealign"](
                {"film": {"name": "dua-v1"}})
        with self.assertRaises(ValueError):
            fusealign.HANDLERS["film.fusealign"]("nope")

    def test_demo_file_hash(self):
        with open("examples/fusealign_demo.json",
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
        self.assertEqual(
            demo["fusealign_warnings"]["facts"]["sha256"],
            PEN_WARN_SHA)
        self.assertEqual(
            demo["fusealign_failure"]["errors"], 4)


if __name__ == "__main__":
    unittest.main()
