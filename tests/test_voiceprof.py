"""اختبارات بوابة film.voiceprof (اتساق ملفات
الصوت، run 123).

ملفات وسطور وتعليقات إثبات القلم الحي نفسها
(عرض فجر: راوٍ رئيسي وضيف)؛ قاموس التجميع
وهاشه والتقارير الجيدة والسيئة والتحذيرية
وSVG والفصول والبيان معاد إنتاجها حرفيًا:
التجميع 229fca8f… والجيدة 6c8b712f… والسيئة
39d68577… (رخصة MIT ونهاية l4 عند 9.5، خطآن،
حقائق a7f89621…) والتحذيرية 5ff1c11c…
(ملفات وسطور بلا عناوين، حقائق 492ef17a…).
PNG الخام f8cc7677… وورقة القلم المنشورة
مركّبة.
"""
import hashlib
import json
import unittest

from white_rose import core, voiceprof

PEN_GOOD_SHA = ("6c8b712f1f5129c7a524d6ca4ccf4d5"
                "63a791a2c1b93b49f13ab211d8515a66b")
PEN_BAD_SHA = ("39d685776dcc153959f957b6f1ae383a"
               "1b74338e912fe1ba075dddfaf99ccd7a")
PEN_WARN_SHA = ("5ff1c11c623b685a5bb71353e0fddeba"
                "82a056dc955a8a6f736023d7ad218d4f")
PEN_COMPILE_SHA = ("229fca8f9cba989332b63228ba2ab1"
                   "ff29a20c882e7e33133c23a13ed32d7f71")
PEN_BAD_FACTS_SHA = ("a7f89621f2f1f26ee4940ec57f75"
                     "9adf2bc050ae55c679b9a4a5ccb72382ea0a")
PEN_WARN_FACTS_SHA = ("492ef17a1d12cb091fea4a8f5eb0"
                      "d7f9656bb0f3fe73112a6270c7394e82ea1b")
PEN_SVG_SHA = ("0df7030e6e18c96f8bc1a20efd44c7a73"
               "aed29a903824b93d3393a5d5954147e")
PEN_CHAPTERS_SHA = ("7f667ca5157d0285afe1b811ef0be"
                    "1e15acfe9951949bc25c8518954b83a6a20")
PEN_MANIFEST_SHA = ("02d4db0357187fcf6c49e4540ab04e"
                    "d4d3772b8dee553c132d70d915c16e7977")
PNG_SHA = ("f8cc7677048ca471f3718158e3c3b9e4847c"
           "64e2a8e6b13596281c45a620e7dd")


def profiles():
    return [{"id": "narrator", "label": "main voice",
             "language": "en",
             "target_pitch_hz": 120,
             "target_rate_wpm": 150,
             "target_loudness_lufs": -16},
            {"id": "guest", "label": "guest voice",
             "language": "en",
             "target_pitch_hz": 200,
             "target_rate_wpm": 160,
             "target_loudness_lufs": -16}]


def lines():
    return [{"id": "l1", "label": "greet",
             "text": "Good morning friend",
             "profile": "narrator", "language": "en",
             "start_s": 0, "end_s": 2,
             "pitch_hz": 121, "rate_wpm": 152,
             "loudness_lufs": -15.8},
            {"id": "l2", "label": "steps",
             "text": "Learn three steps",
             "profile": "narrator", "language": "en",
             "start_s": 2, "end_s": 4,
             "pitch_hz": 119, "rate_wpm": 148,
             "loudness_lufs": -16.2},
            {"id": "l3", "label": "guest",
             "text": "A guest adds one tip",
             "profile": "guest", "language": "en",
             "start_s": 4, "end_s": 6,
             "pitch_hz": 202, "rate_wpm": 158,
             "loudness_lufs": -16.1},
            {"id": "l4", "label": "close",
             "text": "See you tomorrow",
             "profile": "narrator", "language": "en",
             "start_s": 6, "end_s": 8,
             "pitch_hz": 120, "rate_wpm": 150,
             "loudness_lufs": -16}]


def captions():
    return [{"start_s": 0, "end_s": 4,
             "text": "good morning friend"},
            {"start_s": 4, "end_s": 8,
             "text": "guest tip see you"}]


def bundle(**over):
    data = {"board": {"name": "dawn-demo"},
            "licence": "contract-only",
            "title": "dawn-demo",
            "profiles": profiles(), "lines": lines(),
            "duration_s": 8.0,
            "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = voiceprof.voiceprof_compile(
            data["title"], data["profiles"],
            data["lines"], data["duration_s"],
            captions=data["captions"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class VoiceprofCompileTests(unittest.TestCase):
    def compile(self, prof=None, ln=None, **kw):
        kw.setdefault("captions", captions())
        return voiceprof.voiceprof_compile(
            "dawn-demo",
            profiles() if prof is None else prof,
            lines() if ln is None else ln,
            8.0, **kw)

    def test_pen_compile_sha(self):
        self.assertEqual(self.compile()["sha256"],
                         PEN_COMPILE_SHA)

    def test_stats(self):
        st = self.compile()["stats"]
        self.assertEqual(
            (st["profiles"], st["lines"],
             st["captions"]), (2, 4, 2))
        self.assertEqual(st["languages"], ["en"])
        self.assertEqual(st["switches"], 2)
        self.assertEqual(st["dominant_profile"],
                         "narrator")
        self.assertEqual(st["dominant_share"], 0.75)
        self.assertEqual(st["min_consistency"], 1.0)
        self.assertEqual(st["caption_coverage"], 1.0)

    def test_line_deviation(self):
        row = self.compile()["lines"][2]
        self.assertEqual(row["pitch_dev_semitones"],
                         0.172264)
        self.assertEqual(row["rate_dev_pct"], -1.25)
        self.assertEqual(row["loudness_dev_lu"], -0.1)
        self.assertTrue(row["in_tolerance"])

    def test_profile_summaries(self):
        summaries = self.compile()["profile_summaries"]
        self.assertEqual(summaries[0]["lines"], 3)
        self.assertEqual(summaries[0]["share"], 0.75)
        self.assertEqual(summaries[0]["consistency"],
                         1.0)
        self.assertEqual(
            summaries[0]["lines_in_tolerance"], 3)
        self.assertEqual(summaries[1]["share"], 0.25)

    def test_out_of_tolerance_stats(self):
        ln = lines()
        ln[0] = dict(ln[0], pitch_hz=180,
                     rate_wpm=220, loudness_lufs=-8)
        st = self.compile(ln=ln)["stats"]
        self.assertEqual(st["out_of_tolerance"], ["l1"])
        self.assertEqual(st["pitch_out"], ["l1"])
        self.assertEqual(st["rate_out"], ["l1"])
        self.assertEqual(st["loudness_out"], ["l1"])
        self.assertLess(st["min_consistency"], 1.0)

    def test_at_line(self):
        hit = voiceprof.voiceprof_at(
            "dawn-demo", profiles(), lines(), 8.0, 5.0,
            captions=captions())
        self.assertEqual(
            (hit["line"], hit["profile"]),
            ("l3", "guest"))
        self.assertEqual(hit["pitch_dev_semitones"],
                         0.172264)
        self.assertTrue(hit["in_tolerance"])

    def test_at_out_of_range(self):
        for bad_t in (8.0, -1.0):
            with self.assertRaises(ValueError):
                voiceprof.voiceprof_at(
                    "dawn-demo", profiles(), lines(),
                    8.0, bad_t, captions=captions())

    def test_unknown_missing_empty_stats(self):
        ln = lines()
        ln[0] = dict(ln[0], profile="nope", text="")
        ln[1] = dict(ln[1], pitch_hz=None)
        st = self.compile(ln=ln)["stats"]
        self.assertEqual(st["unknown_profile"], ["l1"])
        self.assertEqual(st["missing_measure"], ["l2"])
        self.assertEqual(st["empty_text"], ["l1"])

    def test_language_unused_drift_stats(self):
        prof = profiles() + [
            {"id": "extra", "label": "unused",
             "language": "ar", "target_pitch_hz": 100,
             "target_rate_wpm": 140,
             "target_loudness_lufs": -16}]
        ln = lines()
        ln[0] = dict(ln[0], language="ar")
        ln[3] = dict(ln[3], pitch_hz=170)
        st = self.compile(prof=prof, ln=ln)["stats"]
        self.assertEqual(st["language_mismatch"],
                         ["l1"])
        self.assertEqual(st["unused_profiles"],
                         ["extra"])
        self.assertIn("narrator", st["drift_profiles"])

    def test_empty_stats(self):
        st = self.compile(prof=[], ln=[],
                          captions=[])["stats"]
        self.assertTrue(st["no_profiles"])
        self.assertTrue(st["no_lines"])
        self.assertEqual(st["caption_coverage"], 0.0)
        self.assertIsNone(st["dominant_profile"])

    def test_invalid_inputs(self):
        bad_calls = [
            (("", profiles(), lines(), 8.0), {}),
            (("t", profiles(), lines(), 0), {}),
            (("t", "nope", lines(), 8.0), {}),
            (("t", [{"label": "x"}], lines(), 8.0),
             {}),
            (("t", profiles(), [{"id": "l"}], 8.0),
             {}),
            (("t", profiles(), lines(), 8.0),
             {"max_switches": -1}),
            (("t", profiles(), lines(), 8.0),
             {"max_pitch_drift": "1"}),
            (("t", profiles(), lines(), 8.0),
             {"captions": [{"start_s": 0,
                            "end_s": 0}]}),
        ]
        for args, kw in bad_calls:
            with self.assertRaises(ValueError):
                voiceprof.voiceprof_compile(*args, **kw)

    def test_svg_chapters_manifest_png(self):
        kw = {"captions": captions()}
        args = ("dawn-demo", profiles(), lines(), 8.0)
        svg = voiceprof.voiceprof_svg_text(*args, **kw)
        self.assertEqual(hashlib.sha256(
            svg.encode()).hexdigest(), PEN_SVG_SHA)
        self.assertIn("l3 pitch dev 0.172264", svg)
        chapters = voiceprof.voiceprof_chapters_text(
            *args, **kw)
        self.assertEqual(hashlib.sha256(
            chapters.encode()).hexdigest(),
            PEN_CHAPTERS_SHA)
        self.assertIn("line 4.000..6.000 l3 [guest]",
                      chapters)
        manifest = voiceprof.voiceprof_manifest_text(
            *args, **kw)
        self.assertEqual(hashlib.sha256(
            manifest.encode()).hexdigest(),
            PEN_MANIFEST_SHA)
        self.assertIn("dominant narrator 75%",
                      manifest)
        png = voiceprof.voiceprof_png_bytes(*args, **kw)
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)
        self.assertTrue(png.startswith(b"\x89PNG"))


class VoiceprofGateTests(unittest.TestCase):
    def report(self, **over):
        return voiceprof.voiceprof_report(
            voiceprof.voiceprof_plan(bundle(**over)))

    def codes(self, **over):
        return {f["code"] for f in
                self.report(**over)["findings"]}

    def test_good_pen_sha(self):
        report = self.report()
        self.assertTrue(report["voiceprof_ready"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_COMPILE_SHA)
        self.assertEqual(report_sha(report),
                         PEN_GOOD_SHA)
        self.assertIn(
            "SHIPS", voiceprof.voiceprof_text(
                voiceprof.voiceprof_plan(bundle())))

    def test_bad_pen_sha(self):
        ln = lines()
        ln[-1] = dict(ln[-1], end_s=9.5)
        report = self.report(licence="MIT", lines=ln)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_BAD_FACTS_SHA)
        self.assertEqual(report_sha(report),
                         PEN_BAD_SHA)
        codes = {f["code"] for f in report["findings"]}
        self.assertEqual(
            codes, {"voiceprof-licence",
                    "voiceprof-outside"})

    def test_warn_pen_sha(self):
        prof = [dict(x, label="") for x in profiles()]
        ln = [dict(x, label="") for x in lines()]
        report = self.report(profiles=prof, lines=ln)
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_WARN_FACTS_SHA)
        self.assertEqual(report_sha(report),
                         PEN_WARN_SHA)
        self.assertEqual(report["findings"][0]["code"],
                         "voiceprof-unlabelled")

    def test_board_status_and_failed(self):
        codes = self.codes(board={}, status="weird")
        self.assertIn("voiceprof-board-undeclared",
                      codes)
        self.assertIn("voiceprof-status-unknown", codes)
        self.assertIn("voiceprof-output-failed",
                      self.codes(status="failed"))

    def test_empty_duplicate_unknown_block(self):
        self.assertIn("voiceprof-no-profiles",
                      self.codes(profiles=[]))
        self.assertIn("voiceprof-no-lines",
                      self.codes(lines=[]))
        prof = profiles() + [dict(profiles()[0])]
        self.assertIn("voiceprof-duplicate-id",
                      self.codes(profiles=prof))
        ln = lines()
        ln[0] = dict(ln[0], profile="nope")
        self.assertIn("voiceprof-unknown-profile",
                      self.codes(lines=ln))

    def test_missing_caption_block(self):
        ln = lines()
        ln[0] = dict(ln[0], pitch_hz=None)
        self.assertIn("voiceprof-missing-measure",
                      self.codes(lines=ln))
        self.assertIn("voiceprof-caption-coverage",
                      self.codes(captions=[]))
        self.assertIn(
            "voiceprof-invalid-input",
            self.codes(lines=[{"id": "x"}]))

    def test_tolerance_drift_switch_warn(self):
        ln = lines()
        ln[0] = dict(ln[0], pitch_hz=180)
        ln[3] = dict(ln[3], pitch_hz=170,
                     profile="guest")
        codes = self.codes(lines=ln, max_switches=0)
        self.assertIn("voiceprof-out-of-tolerance",
                      codes)
        self.assertIn(
            "voiceprof-profile-switch-many", codes)

    def test_tampered_rendered(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                title="tampered")
        report = voiceprof.voiceprof_report(
            voiceprof.voiceprof_plan(data))
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("voiceprof-rendered-mismatch",
                      codes)

    def test_waiver_exact_code_reason(self):
        prof = [dict(x, label="") for x in profiles()]
        ln = [dict(x, label="") for x in lines()]
        report = self.report(
            profiles=prof, lines=ln,
            accepted=[{"code": "voiceprof-unlabelled",
                       "reason": "labels not needed"}])
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["waived"],
                         ["voiceprof-unlabelled"])
        codes = self.codes(
            profiles=prof, lines=ln,
            accepted=[{"code": "voiceprof-unlabelled"}])
        self.assertIn("voiceprof-accept-no-reason",
                      codes)

    def test_check_foreign_coverage(self):
        with self.assertRaises(ValueError):
            voiceprof.voiceprof_check(
                {"kind": "narrsync"})
        cov = voiceprof.voiceprof_coverage()
        self.assertEqual((cov["total"], cov["enforced"]),
                         (7, 7))
        self.assertEqual(
            cov["guarantees"],
            ["declared", "tracked", "measured",
             "consistent", "stable", "captioned",
             "rendered"])


class VoiceprofHandlerTests(unittest.TestCase):
    def test_measure_mode(self):
        data = bundle()
        del data["rendered"]
        out = voiceprof.HANDLERS["film.voiceprof"](data)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["voiceprof_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_declared_mode(self):
        out = voiceprof.HANDLERS["film.voiceprof"](
            bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"],
                         "film.voiceprof")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            voiceprof.HANDLERS["film.voiceprof"](
                {"board": {}})

    def test_demo_file_hash(self):
        with open("examples/voiceprof_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 246)
        body = {k: v for k, v in demo.items()
                if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(
            demo["sample_application"]["sha256"],
            PEN_COMPILE_SHA)
        self.assertEqual(
            report_sha(demo["voiceprof_success"]),
            PEN_GOOD_SHA)
        self.assertEqual(
            report_sha(demo["voiceprof_warnings"]),
            PEN_WARN_SHA)
        self.assertEqual(
            report_sha(demo["voiceprof_failure"]),
            PEN_BAD_SHA)


class VoiceprofRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertEqual(len(core.HANDLERS), 247)
        self.assertIn("film.voiceprof", core.HANDLERS)

    def test_plan_selects(self):
        plan = core.plan(
            "ملف صوت راو اتساق حدة voiceprof voice "
            "profile pitch tolerance consistency")
        ids = [s["id"] for s in plan["steps"]]
        self.assertIn("film.voiceprof", ids)


if __name__ == "__main__":
    unittest.main()
