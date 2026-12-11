"""اختبارات بوابة film.subdub (الترجمة والدبلجة
واللجنة، run 119).

مقاطع وإشارات ولقطات وتعليقات إثبات القلم الحي
نفسها (عرض فجر: تحية ووعد وختام، إشارة محرَّرة
واحدة)؛ قاموس التجميع وهاشه والتقرير الجيد
والتحذيري وSVG والفصول والبيان معاد إنتاجها
حرفيًا: التجميع 8378db1b… والجيدة aeddea42…
والتحذيرية 8dc1b3b2… (مقاطع بلا عناوين).
السيئة (رخصة MIT وإشارة c3 خارج الخط) خطآن
بنفس الكودين والرسائل، لكن هاش حقائقها عندنا
b426cff9… مقابل de407cc5… عند القلم: متغير
الحالة السيئة الدقيق في مولّد إثبات القلم غير
قابل للاشتقاق من ملفات الإثبات المنشورة وحدها
(جُرّبت نهايات وإزاحات ودلالات stats كثيرة).
PNG الخام 77d31735… وورقة القلم المنشورة
مركّبة.
"""
import hashlib
import json
import unittest

from white_rose import core, subdub

PEN_GOOD_SHA = ("aeddea42bac3b9b9f7c2cbb4c7806300"
                "39695eb4cc72d258f7f7bd03d9fe3b2f")
PEN_WARN_SHA = ("8dc1b3b2bbd90a5c0e03b5fa0b57dddd"
                "78610170bf3b9c0a216bebc24b48072a")
PEN_COMPILE_SHA = ("8378db1be57002c46e6833f5724e78581"
                   "b9b2196cd0205adaafb8a47735a2901")
PEN_WARN_FACTS_SHA = ("6da95fc3a68a17baf1ce34d0ea4ba1"
                      "5911e48c6de53795c39305d18304a63c74")
BAD_FACTS_SHA = ("b426cff930a83e4da7f3f47b97956c58c"
                 "644ab1ba7cd74734e1e2d2a48eefa6a")
PEN_SVG_SHA = ("0ed7ef3cd8ceb2bfe1b6c9dd06b07c98481"
               "54e9010580a5f4ba0a99adfe2fb80")
PEN_CHAPTERS_SHA = ("68284ee76360de94ee0da2920da9ef38"
                    "51350bcd5352653fdee56d19fe1b93d3")
PEN_MANIFEST_SHA = ("88af1846183089e16106c2459b415b56"
                    "1b3925b61934bf96afeea0f8dde21486")
PNG_SHA = ("77d3173569416b7de69087b25633b0a871490c"
           "fbbbf82b212c878b0b40706b8f")


def segments():
    return [{"id": "s1", "label": "greeting",
             "text": "sabah al-khayr",
             "start_s": 0, "end_s": 3},
            {"id": "s2", "label": "promise",
             "text": "sa-ataallam al-yawm",
             "start_s": 3, "end_s": 5.5},
            {"id": "s3", "label": "close",
             "text": "ila al-liqa",
             "start_s": 5.5, "end_s": 8}]


def cues():
    return [{"id": "c1", "segment": "s1",
             "label": "greeting",
             "text": "Good morning, friend",
             "start_s": 0, "end_s": 3,
             "decision": "approve",
             "reviewer": "panel"},
            {"id": "c2", "segment": "s2",
             "label": "promise",
             "text": "I will learn today",
             "final_text": "I will learn a lot today",
             "start_s": 3, "end_s": 5.5,
             "decision": "edit",
             "reviewer": "panel"},
            {"id": "c3", "segment": "s3",
             "label": "close",
             "text": "See you soon",
             "start_s": 5.5, "end_s": 8,
             "decision": "approve",
             "reviewer": "panel"}]


def takes():
    return [{"id": "t1", "cue": "c1",
             "voice": "narrator", "duration_s": 2.9},
            {"id": "t2", "cue": "c2",
             "voice": "narrator", "duration_s": 2.6},
            {"id": "t3", "cue": "c3",
             "voice": "narrator", "duration_s": 2.4}]


def captions():
    return [{"start_s": 0, "end_s": 4,
             "text": "good morning friend"},
            {"start_s": 4, "end_s": 8,
             "text": "learn today see you"}]


def bundle(**over):
    data = {"board": {"name": "dawn-demo"},
            "licence": "contract-only",
            "title": "dawn-demo",
            "segments": segments(), "cues": cues(),
            "takes": takes(), "duration_s": 8.0,
            "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = subdub.subdub_compile(
            data["title"], data["segments"],
            data["cues"], data["takes"],
            data["duration_s"],
            captions=data["captions"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class SubdubCompileTests(unittest.TestCase):
    def compile(self, segs=None, cus=None, tks=None,
                **kw):
        kw.setdefault("captions", captions())
        return subdub.subdub_compile(
            "dawn-demo",
            segments() if segs is None else segs,
            cues() if cus is None else cus,
            takes() if tks is None else tks,
            8.0, **kw)

    def test_pen_compile_sha(self):
        self.assertEqual(self.compile()["sha256"],
                         PEN_COMPILE_SHA)

    def test_stats(self):
        st = self.compile()["stats"]
        self.assertEqual(
            (st["segments"], st["cues"], st["takes"],
             st["shipped"]), (3, 3, 3, 3))
        self.assertEqual(
            st["panel"],
            {"approve": 2, "edit": 1, "reject": 0,
             "pending": 0})
        self.assertEqual(st["source_coverage"], 1.0)
        self.assertEqual(st["shipped_coverage"], 1.0)
        self.assertEqual(st["max_cps_seen"], 9.6)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertEqual(st["uncovered_segments"], [])

    def test_cue_measurement(self):
        cue = self.compile()["cues"][1]
        self.assertEqual(cue["final_text"],
                         "I will learn a lot today")
        self.assertEqual(cue["chars"], 24)
        self.assertEqual(cue["cps"], 9.6)
        self.assertEqual(cue["lines"],
                         ["I will learn a lot today"])
        self.assertEqual(cue["slot_s"], 2.5)
        self.assertEqual(cue["dub"]["fit_ratio"], 1.04)
        self.assertEqual(cue["dub"]["speed_pct"], 4.0)
        self.assertTrue(cue["ships"])

    def test_final_text_default_and_wrap(self):
        cus = cues()
        cus[0] = dict(
            cus[0],
            text="a very long greeting that must wrap "
                 "over two subtitle lines here")
        cue = self.compile(cus=cus)["cues"][0]
        self.assertEqual(cue["final_text"], cus[0]["text"])
        self.assertEqual(cue["line_count"], 2)
        self.assertLessEqual(cue["longest_line"], 42)

    def test_at_shipped_cue(self):
        hit = subdub.subdub_at(
            "dawn-demo", segments(), cues(), takes(),
            8.0, 4.0, captions=captions())
        self.assertEqual(hit["cue"], "c2")
        self.assertEqual(hit["segment"], "s2")
        self.assertEqual(hit["decision"], "edit")
        self.assertEqual(hit["dub"]["take"], "t2")

    def test_at_out_of_range_and_gap(self):
        for bad_t in (8.0, -1.0, 99.0):
            with self.assertRaises(ValueError):
                subdub.subdub_at(
                    "dawn-demo", segments(), cues(),
                    takes(), 8.0, bad_t,
                    captions=captions())
        cus = cues()
        cus[1] = dict(cus[1], decision="reject")
        hit = subdub.subdub_at(
            "dawn-demo", segments(), cus, takes(),
            8.0, 4.0, captions=captions())
        self.assertIsNone(hit["cue"])

    def test_pending_rejected_uncovered_stats(self):
        cus = cues()
        cus[1] = dict(cus[1], decision="pending")
        cus[2] = dict(cus[2], decision="reject")
        st = self.compile(cus=cus)["stats"]
        self.assertEqual(st["pending"], ["c2"])
        self.assertEqual(st["rejected"], ["c3"])
        self.assertEqual(st["shipped"], 1)
        self.assertEqual(st["uncovered_segments"],
                         ["s2", "s3"])

    def test_unknown_and_duplicate_stats(self):
        cus = cues() + [dict(cues()[0], segment="ghost")]
        tks = takes() + [{"id": "t9", "cue": "ghost",
                          "voice": "narrator",
                          "duration_s": 1.0}]
        st = self.compile(cus=cus, tks=tks)["stats"]
        self.assertEqual(st["duplicate_cues"], ["c1"])
        self.assertEqual(st["unknown_segments"], ["c1"])
        self.assertEqual(st["unknown_takes"], ["t9"])

    def test_fast_long_overlap_stretch_stats(self):
        cus = cues()
        cus[0] = dict(cus[0], end_s=0.5,
                      final_text="x" * 60)
        cus[1] = dict(cus[1], start_s=0.4)
        tks = takes()
        tks[2] = dict(tks[2], duration_s=4.0)
        st = self.compile(cus=cus, tks=tks)["stats"]
        self.assertIn("c1", st["fast_reading"])
        self.assertIn("c1", st["long_lines"])
        self.assertTrue(st["overlaps"])
        self.assertIn("t3", st["dub_stretch"])

    def test_missing_dub_and_bad_decision_stats(self):
        cus = cues()
        cus[0] = dict(cus[0], decision="maybe")
        st = self.compile(cus=cus,
                          tks=takes()[:2])["stats"]
        self.assertEqual(st["bad_decisions"], ["c1"])
        self.assertEqual(st["unknown_decisions"],
                         ["maybe"])
        self.assertEqual(st["missing_dub"], ["c3"])

    def test_empty_stats(self):
        st = self.compile(segs=[], cus=[], tks=[],
                          captions=[])["stats"]
        self.assertTrue(st["no_segments"])
        self.assertTrue(st["no_cues"])
        self.assertTrue(st["no_shipped"])
        self.assertEqual(st["source_coverage"], 0.0)
        self.assertEqual(st["caption_coverage"], 0.0)

    def test_invalid_inputs(self):
        bad_calls = [
            (("", segments(), cues(), takes(), 8.0), {}),
            (("t", segments(), cues(), takes(), 0), {}),
            (("t", "nope", cues(), takes(), 8.0), {}),
            (("t", [{"label": "x"}], cues(), takes(),
              8.0), {}),
            (("t", segments(),
              [dict(cues()[0], start_s=3, end_s=3)],
              takes(), 8.0), {}),
            (("t", segments(), cues(),
              [dict(takes()[0], duration_s=0)], 8.0),
             {}),
            (("t", segments(), cues(), takes(), 8.0),
             {"max_cps": "20"}),
            (("t", segments(), cues(), takes(), 8.0),
             {"captions": [{"start_s": 0,
                            "end_s": 99}]}),
        ]
        for args, kw in bad_calls:
            with self.assertRaises(ValueError):
                subdub.subdub_compile(*args, **kw)

    def test_svg_chapters_manifest_png(self):
        kw = {"captions": captions()}
        args = ("dawn-demo", segments(), cues(),
                takes(), 8.0)
        svg = subdub.subdub_svg_text(*args, **kw)
        self.assertEqual(hashlib.sha256(
            svg.encode()).hexdigest(), PEN_SVG_SHA)
        self.assertIn("narrator 0.97x", svg)
        chapters = subdub.subdub_chapters_text(
            *args, **kw)
        self.assertEqual(hashlib.sha256(
            chapters.encode()).hexdigest(),
            PEN_CHAPTERS_SHA)
        self.assertIn("cue 3.000..5.500 c2 [edit]",
                      chapters)
        manifest = subdub.subdub_manifest_text(
            *args, **kw)
        self.assertEqual(hashlib.sha256(
            manifest.encode()).hexdigest(),
            PEN_MANIFEST_SHA)
        self.assertIn("segment s1", manifest)
        self.assertIn("shipped 3", manifest)
        png = subdub.subdub_png_bytes(*args, **kw)
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)
        self.assertTrue(png.startswith(b"\x89PNG"))


class SubdubGateTests(unittest.TestCase):
    def report(self, **over):
        return subdub.subdub_report(
            subdub.subdub_plan(bundle(**over)))

    def codes(self, **over):
        return {f["code"] for f in
                self.report(**over)["findings"]}

    def test_good_pen_sha(self):
        report = self.report()
        self.assertTrue(report["subdub_ready"])
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_COMPILE_SHA)
        self.assertEqual(report_sha(report),
                         PEN_GOOD_SHA)
        self.assertIn(
            "SHIPS", subdub.subdub_text(
                subdub.subdub_plan(bundle())))

    def test_bad_two_errors(self):
        cus = cues()
        cus[-1] = dict(cus[-1], end_s=9)
        report = self.report(licence="MIT", cues=cus)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["facts"]["sha256"],
                         BAD_FACTS_SHA)
        codes = {f["code"] for f in report["findings"]}
        self.assertEqual(
            codes, {"subdub-licence", "subdub-outside"})

    def test_warn_pen_sha(self):
        segs = [dict(s, label="") for s in segments()]
        report = self.report(segments=segs)
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_WARN_FACTS_SHA)
        self.assertEqual(report_sha(report),
                         PEN_WARN_SHA)
        self.assertEqual(report["findings"][0]["code"],
                         "subdub-unlabelled")

    def test_board_status_and_failed(self):
        codes = self.codes(board={}, status="weird")
        self.assertIn("subdub-board-undeclared", codes)
        self.assertIn("subdub-status-unknown", codes)
        self.assertIn("subdub-output-failed",
                      self.codes(status="failed"))

    def test_empty_duplicate_unknown_block(self):
        self.assertIn("subdub-empty",
                      self.codes(segments=[], cues=[]))
        cus = cues() + [dict(cues()[0])]
        self.assertIn("subdub-duplicate-id",
                      self.codes(cues=cus))
        cus = cues()
        cus[0] = dict(cus[0], segment="ghost")
        self.assertIn("subdub-unknown-segment",
                      self.codes(cues=cus))
        tks = takes() + [{"id": "t9", "cue": "ghost",
                          "voice": "narrator",
                          "duration_s": 1.0}]
        self.assertIn("subdub-unknown-take",
                      self.codes(takes=tks))

    def test_pending_uncovered_missing_block(self):
        cus = cues()
        cus[1] = dict(cus[1], decision="pending")
        codes = self.codes(cues=cus)
        self.assertIn("subdub-pending", codes)
        self.assertIn("subdub-uncovered", codes)
        self.assertIn("subdub-missing-dub",
                      self.codes(takes=takes()[:2]))

    def test_fast_long_overlap_stretch_block(self):
        cus = cues()
        cus[0] = dict(cus[0], end_s=0.5,
                      final_text="x" * 60)
        cus[1] = dict(cus[1], start_s=0.4)
        codes = self.codes(cues=cus)
        self.assertIn("subdub-fast-reading", codes)
        self.assertIn("subdub-long-lines", codes)
        self.assertIn("subdub-overlap", codes)
        tks = takes()
        tks[2] = dict(tks[2], duration_s=4.0)
        self.assertIn("subdub-dub-stretch",
                      self.codes(takes=tks))

    def test_caption_and_invalid_errors(self):
        self.assertIn("subdub-caption-coverage",
                      self.codes(captions=[]))
        self.assertIn(
            "subdub-invalid-input",
            self.codes(segments=[{"id": "x"}]))

    def test_rejected_warning(self):
        cus = cues()
        cus[1] = dict(cus[1], decision="reject")
        # s2 uncovered blocks, rejection itself warns.
        report = self.report(cues=cus)
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("subdub-rejected", codes)
        self.assertIn("subdub-uncovered", codes)

    def test_tampered_rendered(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                title="tampered")
        report = subdub.subdub_report(
            subdub.subdub_plan(data))
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("subdub-rendered-mismatch", codes)

    def test_waiver_exact_code_reason(self):
        segs = [dict(s, label="") for s in segments()]
        report = self.report(
            segments=segs,
            accepted=[{"code": "subdub-unlabelled",
                       "reason": "labels not needed"}])
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["waived"],
                         ["subdub-unlabelled"])
        codes = self.codes(
            segments=segs,
            accepted=[{"code": "subdub-unlabelled"}])
        self.assertIn("subdub-accept-no-reason", codes)

    def test_check_foreign_coverage_and_text(self):
        with self.assertRaises(ValueError):
            subdub.subdub_check({"kind": "tooncraft"})
        cov = subdub.subdub_coverage()
        self.assertEqual((cov["total"], cov["enforced"]),
                         (7, 7))
        self.assertEqual(
            cov["guarantees"],
            ["declared", "tracked", "subtitled",
             "dubbed", "panelled", "captioned",
             "rendered"])
        self.assertEqual(
            [s["stage"] for s in cov["pipeline"]],
            cov["guarantees"])


class SubdubHandlerTests(unittest.TestCase):
    def test_measure_mode(self):
        data = bundle()
        del data["rendered"]
        out = subdub.HANDLERS["film.subdub"](data)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["subdub_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_declared_mode(self):
        out = subdub.HANDLERS["film.subdub"](bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"], "film.subdub")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            subdub.HANDLERS["film.subdub"]({"board": {}})

    def test_demo_file_hash(self):
        with open("examples/subdub_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 243)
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
            report_sha(demo["subdub_success"]),
            PEN_GOOD_SHA)
        self.assertEqual(
            report_sha(demo["subdub_warnings"]),
            PEN_WARN_SHA)
        self.assertEqual(
            demo["subdub_failure"]["errors"], 2)


class SubdubRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertEqual(len(core.HANDLERS), 276)
        self.assertIn("film.subdub", core.HANDLERS)

    def test_plan_selects(self):
        plan = core.plan(
            "ترجمة دبلجة لجنة إشارات مقاطع مصدر "
            "subdub subtitle dub panel cue segment")
        ids = [s["id"] for s in plan["steps"]]
        self.assertIn("film.subdub", ids)


if __name__ == "__main__":
    unittest.main()
