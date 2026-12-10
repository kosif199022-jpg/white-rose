"""اختبارات بوابة film.phonepost (توقيت احتمالات الفونيمات).

إطارات إثبات القلم الحي نفسها (105 إطارات: صمت، دفقة
a-l-a-?-u، توقف، دفقة s-a، صمت)؛ قاموس التقرير وهاشاته
معاد إنتاجها حرفيًا: الجيدة sha ‏2e0ec274… والتحذيرية
bc2cf87a… بتحذيرين، والسيئة 4 أخطاء بنفس الأكواد.
"""
import copy
import hashlib
import json
import unittest

from white_rose import phonepost

PEN_GOOD_SHA = ("2e0ec274e372a92b4f378d32c68beed88ceba216"
                "ad57a06e2d560f9b2ebdd17f")
PEN_WARN_SHA = ("bc2cf87ad3146a5f4404fb62b5f411cbabdf6db96"
                "ad8056a1ede0a1ea8eaf5e4")
SOURCE = {"engine": "wakephonehubert",
          "licence": "Apache-2.0", "per_percent": 37.46}
WARN_SOURCE = {"engine": "wakephonehubert",
               "licence": "Apache-2.0", "per_percent": 78.74}


def sp(phone, p=0.8):
    return {"vad": 0.9, "phones": {phone: p, "x": 0.1}}


def sil(vad=0.05):
    return {"vad": vad, "phones": {}}


def frames():
    return ([sil()] * 10 + [sp("a")] * 10 + [sp("l")] * 10
            + [sp("a")] * 10 + [sp("h", 0.2)] * 5
            + [sp("u")] * 5 + [sil(0.1)] * 15
            + [sp("s")] * 15 + [sp("a")] * 15
            + [sil()] * 10)


def bundle(frames_in=None, rendered=None, film=None,
           source=None, lag_ms=100.0, **extra):
    frames_in = frames() if frames_in is None else frames_in
    source = SOURCE if source is None else source
    if rendered is None:
        rendered = phonepost.phonepost_compile(
            frames_in, lag_ms=lag_ms, source=source)
    out = {"film": ({"name": "dua-thursday-v1"}
                    if film is None else film),
           "source": source, "frames": frames_in,
           "frame_ms": 20.0, "lag_ms": lag_ms,
           "rendered": rendered,
           "status": rendered.get("status"),
           "accepted": []}
    out.update(extra)
    return out


def codes(report):
    return [f["code"] for f in report["findings"]]


def report_of(bundle_in):
    return phonepost.phonepost_report(
        phonepost.phonepost_plan(bundle_in))


class CompileTests(unittest.TestCase):
    def test_pen_good_facts(self):
        r = phonepost.phonepost_compile(
            frames(), lag_ms=100.0, source=SOURCE)
        self.assertEqual(r["sha256"], PEN_GOOD_SHA)
        self.assertEqual((r["frame_count"],
                          r["segment_count"]), (105, 2))
        self.assertEqual(
            [(s["start_s"], s["end_s"])
             for s in r["segments"]],
            [(0.1, 0.9), (1.2, 1.8)])
        self.assertEqual(
            [x["phone"] for x in r["phone_runs"]],
            ["a", "l", "a", "?", "u", "s", "a"])
        self.assertEqual(r["speech_frames"], 70)
        self.assertEqual(r["speech_share"], 0.6667)
        self.assertEqual(r["uncertain_frames"], 5)
        self.assertEqual(r["uncertain_share"], 0.0714)
        self.assertEqual(r["mean_top_prob"], 0.7571)
        self.assertEqual(r["mean_entropy"], 0.419)
        self.assertEqual(r["mean_vad_speech"], 0.9)
        self.assertEqual(r["duration_s"], 2.1)
        self.assertEqual(r["phone_inventory"],
                         {"a": 35, "s": 15, "l": 10, "u": 5})
        self.assertFalse(r["is_transcript"])

    def test_pen_warn_facts(self):
        r = phonepost.phonepost_compile(
            frames(), lag_ms=200.0, source=WARN_SOURCE)
        self.assertEqual(r["sha256"], PEN_WARN_SHA)
        self.assertEqual(
            [(s["start_s"], s["end_s"])
             for s in r["segments"]],
            [(0.0, 0.8), (1.1, 1.7)])

    def test_lag_clamps_at_zero(self):
        r = phonepost.phonepost_compile(
            [sp("a")] * 10 + [sil()] * 20, lag_ms=500.0)
        self.assertEqual(r["segments"][0]["start_s"], 0.0)
        self.assertEqual(r["phone_runs"][0]["start_s"], 0.0)

    def test_hysteresis_holds_between_thresholds(self):
        seq = ([sil()] * 5 + [sp("a")] * 5
               + [{"vad": 0.5, "phones": {"a": 0.8}}] * 5
               + [sil(0.39)] * 5 + [sil()] * 10)
        r = phonepost.phonepost_compile(seq)
        self.assertEqual(r["segment_count"], 1)
        self.assertEqual(r["segments"][0]["frames"], 10)

    def test_short_run_dropped_and_counted(self):
        seq = ([sil()] * 10 + [sp("a")] * 2 + [sil()] * 10
               + [sp("s")] * 10 + [sil()] * 10)
        r = phonepost.phonepost_compile(seq)
        self.assertEqual(r["dropped_short_runs"], 1)
        self.assertEqual(r["segment_count"], 1)

    def test_short_gap_merged_and_counted(self):
        seq = ([sil()] * 10 + [sp("a")] * 10 + [sil()] * 3
               + [sp("s")] * 10 + [sil()] * 10)
        r = phonepost.phonepost_compile(seq)
        self.assertEqual(r["merged_gaps"], 1)
        self.assertEqual(r["segment_count"], 1)
        self.assertEqual(r["segments"][0]["frames"], 23)
        self.assertEqual(r["uncertain_frames"], 3)

    def test_weak_and_empty_frames_uncertain(self):
        seq = ([sil()] * 10 + [sp("h", 0.2)] * 5
               + [{"vad": 0.9, "phones": {}}] * 5
               + [sp("a")] * 10 + [sil()] * 10)
        r = phonepost.phonepost_compile(seq)
        self.assertEqual(r["uncertain_frames"], 10)
        self.assertEqual([x["phone"] for x in r["phone_runs"]],
                         ["?", "a"])
        self.assertNotIn("h", r["phone_inventory"])

    def test_argmax_tie_breaks_by_symbol(self):
        frame = {"vad": 0.9, "phones": {"a": 0.4, "b": 0.4}}
        r = phonepost.phonepost_compile(
            [sil()] * 5 + [frame] * 10 + [sil()] * 10)
        self.assertEqual(r["phone_runs"][0]["phone"], "b")

    def test_zero_prob_dropped_mass_tolerance(self):
        frame = {"vad": 0.9,
                 "phones": {"a": 1.0, "b": 0.0, "c": 0.001}}
        r = phonepost.phonepost_compile(
            [sil()] * 5 + [frame] * 10 + [sil()] * 10)
        self.assertEqual(r["phone_runs"][0]["phone"], "a")
        self.assertEqual(r["mean_top_prob"], 1.0)

    def test_posterior_mass_over_one_refused(self):
        bad = [{"vad": 0.9, "phones": {"a": 0.8, "b": 0.5}}]
        with self.assertRaises(ValueError):
            phonepost.phonepost_compile(bad * 30)

    def test_probability_ranges_refused(self):
        for bad in ({"vad": 1.5, "phones": {}},
                    {"vad": 0.9, "phones": {"a": -0.1}},
                    {"vad": "high", "phones": {}},
                    {"vad": True, "phones": {}},
                    {"vad": 0.9, "phones": {"": 0.5}},
                    {"vad": 0.9, "phones": {"toolongsym": 0.5}}):
            with self.assertRaises(ValueError):
                phonepost.phonepost_compile([bad] * 30)

    def test_budgets_refuse_never_truncate(self):
        with self.assertRaises(ValueError):
            phonepost.phonepost_compile(
                [sil()] * (phonepost.PHONEPOST_MAX_FRAMES + 1))
        many = {"vad": 0.9, "phones": {
            "p%d" % i: 0.01 for i in range(33)}}
        with self.assertRaises(ValueError):
            phonepost.phonepost_compile([many] * 30)
        with self.assertRaises(ValueError):
            phonepost.phonepost_compile([])

    def test_params_validated(self):
        for kwargs in ({"frame_ms": 0}, {"frame_ms": 1001},
                       {"lag_ms": -1}, {"lag_ms": 5001},
                       {"vad_on": 0.4, "vad_off": 0.4},
                       {"min_phone_prob": 0},
                       {"min_speech_frames": -1},
                       {"merge_gap_frames": 1.5}):
            with self.assertRaises(ValueError):
                phonepost.phonepost_compile(frames(), **kwargs)

    def test_png_bytes_deterministic(self):
        a = phonepost.phonepost_png_bytes(frames(), lag_ms=100)
        b = phonepost.phonepost_png_bytes(frames(), lag_ms=100)
        self.assertEqual(a, b)
        self.assertTrue(a.startswith(b"\x89PNG\r\n\x1a\n"))


class GateTests(unittest.TestCase):
    def test_pen_good_ships(self):
        report = report_of(bundle())
        self.assertTrue(report["ok"])
        self.assertTrue(report["phonepost_ready"])
        self.assertTrue(report["complete"])
        self.assertTrue(report["phonepost_verified"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_GOOD_SHA)
        self.assertEqual(
            report["text"],
            "phonepost: 0 error(s), 0 warning(s), "
            "phonepost_ready=True — SHIPS")

    def test_pen_warn_lag_and_per(self):
        report = report_of(bundle(lag_ms=200.0,
                                  source=WARN_SOURCE))
        self.assertTrue(report["ok"])
        self.assertFalse(report["phonepost_ready"])
        self.assertFalse(report["phonepost_verified"])
        self.assertEqual(codes(report),
                         ["phonepost-lag-large",
                          "phonepost-per-high"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_WARN_SHA)

    def test_pen_bad_four_errors(self):
        rendered = copy.deepcopy(
            phonepost.phonepost_compile(
                frames(), lag_ms=100, source=SOURCE))
        rendered["sha256"] = "0" * 64
        report = report_of(bundle(
            rendered=rendered, film={"name": ""},
            source={"engine": "borrowed featurizer",
                    "licence": "unknown",
                    "per_percent": 37.46,
                    "claims_transcript": True}))
        self.assertEqual(report["errors"], 4)
        self.assertEqual(codes(report), [
            "phonepost-film-undeclared",
            "phonepost-licence-unknown",
            "phonepost-transcript-claim",
            "phonepost-rendered-mismatch"])
        self.assertFalse(report["complete"])
        self.assertFalse(report["phonepost_ready"])

    def test_undeclared_source(self):
        report = report_of(bundle(source={}))
        self.assertIn("phonepost-source-undeclared",
                      codes(report))
        self.assertIn("phonepost-licence-unknown",
                      codes(report))

    def test_too_few_frames(self):
        report = report_of(bundle(
            frames_in=[sp("a")] * 10,
            rendered={"status": "completed"}))
        self.assertIn("phonepost-too-few-frames",
                      codes(report))

    def test_invalid_input(self):
        bad = frames()
        bad[12] = {"vad": 2.0, "phones": {}}
        report = report_of(bundle(
            frames_in=bad,
            rendered={"status": "completed"}))
        self.assertIn("phonepost-invalid-input",
                      codes(report))

    def test_measured_mismatch(self):
        rendered = phonepost.phonepost_compile(
            frames(), lag_ms=100.0, source=SOURCE)
        rendered["segment_count"] = 9
        report = report_of(bundle(rendered=rendered))
        self.assertEqual(codes(report),
                         ["phonepost-measured-mismatch"])

    def test_no_speech_and_share_extreme(self):
        report = report_of(bundle(frames_in=[sil()] * 100,
                                  lag_ms=0.0))
        self.assertIn("phonepost-no-speech", codes(report))
        self.assertIn("phonepost-speech-share-extreme",
                      codes(report))
        self.assertFalse(report["ok"])

    def test_speech_share_high_warns(self):
        seq = [sil()] * 4 + [sp("a")] * 92 + [sil()] * 4
        report = report_of(bundle(frames_in=seq, lag_ms=0.0))
        self.assertEqual(codes(report),
                         ["phonepost-speech-share-high"])
        self.assertTrue(report["ok"])
        self.assertFalse(report["phonepost_ready"])

    def test_uncertain_many_warns_high_errors(self):
        many = ([sil()] * 30 + [sp("h", 0.2)] * 16
                + [sp("a")] * 24 + [sil()] * 30)
        report = report_of(bundle(frames_in=many, lag_ms=0.0))
        self.assertEqual(codes(report),
                         ["phonepost-uncertain-many"])
        high = ([sil()] * 30 + [sp("h", 0.2)] * 28
                + [sp("a")] * 12 + [sil()] * 30)
        report = report_of(bundle(frames_in=high, lag_ms=0.0))
        self.assertIn("phonepost-uncertain-high",
                      codes(report))
        self.assertFalse(report["ok"])

    def test_per_undeclared_and_weak_posteriors(self):
        source = {"engine": "wakephonehubert",
                  "licence": "Apache-2.0"}
        report = report_of(bundle(source=source))
        self.assertEqual(codes(report),
                         ["phonepost-per-undeclared"])
        weak = [sil()] * 30 + [sp("a", 0.4)] * 40 \
            + [sil()] * 30
        report = report_of(bundle(frames_in=weak, lag_ms=0.0))
        self.assertEqual(codes(report),
                         ["phonepost-weak-posteriors"])

    def test_status_unknown_and_failed(self):
        report = report_of(bundle(status="running"))
        self.assertIn("phonepost-status-unknown",
                      codes(report))
        rendered = phonepost.phonepost_compile(
            frames(), lag_ms=100.0, source=SOURCE)
        rendered["status"] = "failed"
        report = report_of(bundle(rendered=rendered))
        self.assertEqual(codes(report),
                         ["phonepost-output-failed"])

    def test_accepted_waiver_keeps_unverified(self):
        report = report_of(bundle(
            lag_ms=200.0, source=WARN_SOURCE,
            accepted=[
                {"code": "phonepost-lag-large",
                 "reason": "lag measured on device"},
                {"code": "phonepost-per-high",
                 "reason": "timing aid only"}]))
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["waived"],
                         ["phonepost-lag-large",
                          "phonepost-per-high"])
        self.assertFalse(report["phonepost_verified"])
        self.assertFalse(report["phonepost_ready"])

    def test_accepted_needs_reason_and_real_code(self):
        report = report_of(bundle(
            lag_ms=200.0, source=WARN_SOURCE,
            accepted=[{"code": "phonepost-lag-large",
                       "reason": ""},
                      {"code": "phonepost-nope",
                       "reason": "x"}]))
        self.assertIn("phonepost-accept-no-reason",
                      codes(report))
        self.assertIn("phonepost-accept-unknown-code",
                      codes(report))

    def test_coverage_six_guarantees(self):
        cov = phonepost.phonepost_coverage()
        self.assertEqual(cov["total"], 6)
        self.assertEqual(cov["enforced"], 6)
        self.assertEqual(cov["guarantees"],
                         ["declared", "frames", "segments",
                          "phones", "honesty", "output"])

    def test_plan_not_dict_and_check_kind(self):
        with self.assertRaises(ValueError):
            phonepost.phonepost_plan("nope")
        with self.assertRaises(ValueError):
            phonepost.phonepost_check({"kind": "other"})


class HandlerTests(unittest.TestCase):
    def test_handler_measure_mode(self):
        r = phonepost.HANDLERS["film.phonepost"]({
            "film": {"name": "dua-thursday-v1"},
            "source": SOURCE, "frames": frames(),
            "lag_ms": 100.0})
        self.assertEqual(r["mode"], "measure")
        self.assertEqual(r["capability"], "film.phonepost")
        self.assertTrue(r["phonepost_ready"])
        self.assertEqual(r["rendered"]["sha256"],
                         PEN_GOOD_SHA)

    def test_handler_declared_mode(self):
        r = phonepost.HANDLERS["film.phonepost"](bundle())
        self.assertEqual(r["mode"], "declared")
        self.assertNotIn("rendered", r)
        self.assertTrue(r["phonepost_ready"])
        self.assertIn("film.phonepost", phonepost.INFO)

    def test_handler_needs_input(self):
        with self.assertRaises(ValueError):
            phonepost.HANDLERS["film.phonepost"]({"film": {}})
        with self.assertRaises(ValueError):
            phonepost.HANDLERS["film.phonepost"]("nope")

    def test_demo_file_hash(self):
        with open("examples/phonepost_demo.json",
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
            demo["phonepost_warnings"]["facts"]["sha256"],
            PEN_WARN_SHA)
        self.assertEqual(
            demo["phonepost_failure"]["errors"], 4)


if __name__ == "__main__":
    unittest.main()
