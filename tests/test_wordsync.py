"""اختبارات بوابة film.wordsync (السرد المتزامن
كلمةً كلمة، run 124).

كلمات نص ومسموع وتعليقات إثبات القلم الحي
نفسها (عرض فجر: ثماني كلمات هدف كل ثانية
ومسموعة بعد 50ms)؛ قاموس التجميع وهاشه
والتقارير الجيدة والسيئة والتحذيرية وSVG
والفصول والبيان معاد إنتاجها حرفيًا: التجميع
75401a77… والجيدة 52240aa4… والسيئة
4ed4788c… (رخصة MIT وكلمة أخيرة حتى 9.5،
خطآن بلا تحذير، حقائق 90d89b95…) والتحذيرية
9e95acbf… (كلمات بلا عناوين، حقائق
e9fd67f1…). PNG الخام 657da82a… وورقة القلم
المنشورة مركّبة.
"""
import hashlib
import json
import unittest

from white_rose import core, wordsync

PEN_GOOD_SHA = ("52240aa4fae75ca62506ec1bfbb7276"
                "14b36c449fd8e441e68894186cc9068db")
PEN_BAD_SHA = ("4ed4788c8d016f62df3e43b564d558f1"
               "3cc56a83a6410b0d139d2461d162a176")
PEN_WARN_SHA = ("9e95acbf9da64899f323c828af848292"
                "2c593a4599ea88bafdc4051ca1d3839b")
PEN_COMPILE_SHA = ("75401a77bf63ecf56ba6a1961599a19"
                   "102b5187ee3496d90b27cf0a2c9db6b9d")
PEN_BAD_FACTS_SHA = ("90d89b951c7a3784841786bec769b2"
                     "775f7beac8fd3e94cc38e6bf3ff226b41e")
PEN_WARN_FACTS_SHA = ("e9fd67f16cad57f820dd89c8336e35"
                      "545e55cac4cd136c444d8db9424c6c12cc")
PEN_SVG_SHA = ("8d05fe13f49eabdfda2acab5ae42be637"
               "ffe8db154cde48eec08f8f4b6ca03aa")
PEN_CHAPTERS_SHA = ("bbe4e1d48fde745814aaea02ce71ad6"
                    "3b15ba9bb3b469c738d9c427b11d01d02")
PEN_MANIFEST_SHA = ("321fdc5a39ca00f47e625b88a949dfd"
                    "b8164d7ee70697a03854b3f49da2a31db")
PNG_SHA = ("657da82a8cf3a54bb05d72444eea050f7691"
           "66de4961fc019ae39905c84d1754")


def script():
    words = ("Good morning friend learn three "
             "steps today now").split()
    return [{"id": "w%d" % (i + 1), "label": word,
             "word": word, "target_start_s": i,
             "target_end_s": i + 1}
            for i, word in enumerate(words)]


def heard():
    words = ("good morning friend learn three "
             "steps today now").split()
    return [{"id": "h%d" % (i + 1), "label": word,
             "word": word, "start_s": i + 0.05,
             "end_s": 8.0 if i == 7 else i + 1.05,
             "confidence": 0.95}
            for i, word in enumerate(words)]


def captions():
    return [{"start_s": 0, "end_s": 4,
             "text": "good morning friend learn"},
            {"start_s": 4, "end_s": 8,
             "text": "three steps today now"}]


def bundle(**over):
    data = {"board": {"name": "dawn-demo"},
            "licence": "contract-only",
            "title": "dawn-demo",
            "script": script(), "heard": heard(),
            "duration_s": 8.0,
            "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = wordsync.wordsync_compile(
            data["title"], data["script"],
            data["heard"], data["duration_s"],
            captions=data["captions"],
            tolerance_ms=data.get("tolerance_ms", 250.0),
            max_drift_ms=data.get("max_drift_ms", 500.0),
            fps=data.get("fps", 30))
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class WordsyncCompileTests(unittest.TestCase):
    def compile(self, sc=None, he=None, **kw):
        kw.setdefault("captions", captions())
        return wordsync.wordsync_compile(
            "dawn-demo",
            script() if sc is None else sc,
            heard() if he is None else he,
            8.0, **kw)

    def test_pen_compile_sha(self):
        self.assertEqual(self.compile()["sha256"],
                         PEN_COMPILE_SHA)

    def test_stats(self):
        st = self.compile()["stats"]
        self.assertEqual(
            (st["script_words"], st["heard_words"],
             st["matched"]), (8, 8, 8))
        self.assertEqual(st["accuracy"], 1.0)
        self.assertEqual(st["mean_abs_error_ms"], 50.0)
        self.assertEqual(st["drift_ms"], 0.0)
        self.assertEqual(st["on_time"], 8)
        self.assertEqual(st["caption_coverage"], 1.0)

    def test_pair_measurement(self):
        out = self.compile()
        self.assertEqual(out["pairs"][0]["error_ms"],
                         50.0)
        self.assertEqual(
            out["highlight_runs"][5]["word"], "steps")
        self.assertEqual(out["stats"]["edit_distance"],
                         0)

    def test_at_word(self):
        hit = wordsync.wordsync_at(
            "dawn-demo", script(), heard(), 8.0, 5.2,
            captions=captions())
        self.assertEqual(
            (hit["word_id"], hit["word"], hit["class"]),
            ("w6", "steps", "on_time"))

    def test_at_out_of_range(self):
        for bad_t in (8.0, -1.0):
            with self.assertRaises(ValueError):
                wordsync.wordsync_at(
                    "dawn-demo", script(), heard(),
                    8.0, bad_t, captions=captions())

    def test_early_and_late(self):
        he = heard()
        he[0] = dict(he[0], start_s=0.0, end_s=0.5)
        he[1] = dict(he[1], start_s=1.6, end_s=2.6)
        sc = script()
        sc[0] = dict(sc[0], target_start_s=0.5,
                     target_end_s=1.0)
        st = self.compile(sc=sc, he=he)["stats"]
        self.assertEqual(st["early"], ["w1"])
        self.assertEqual(st["late"], ["w2"])

    def test_missed_extra_substituted(self):
        he = heard()
        he = he[:2] + he[3:]
        he.append({"id": "h9", "label": "please",
                   "word": "please", "start_s": 7.9,
                   "end_s": 8.0, "confidence": 0.9})
        st = self.compile(he=he)["stats"]
        self.assertEqual(st["missed"], ["w3"])
        self.assertEqual(st["extra"], ["h9"])
        he2 = heard()
        he2[2] = dict(he2[2], word="stranger")
        st2 = self.compile(he=he2)["stats"]
        self.assertEqual(st2["substituted"], ["w3"])

    def test_drift_between_halves(self):
        he = heard()
        for i in range(4, 8):
            he[i] = dict(
                he[i],
                start_s=he[i]["start_s"] - 0.04
                if i == 7 else he[i]["start_s"] + 0.8,
                end_s=8.0 if i == 7
                else he[i]["end_s"] + 0.8)
        st = self.compile(he=he,
                          max_drift_ms=100.0)["stats"]
        self.assertGreater(st["drift_ms"], 100.0)
        self.assertTrue(st["drift_over"])

    def test_empty_stats(self):
        st = self.compile(sc=[], he=[],
                          captions=[])["stats"]
        self.assertTrue(st["no_script"])
        self.assertTrue(st["no_heard"])
        self.assertEqual(st["caption_coverage"], 0.0)
        self.assertIsNone(st["accuracy"])

    def test_invalid_inputs(self):
        bad_calls = [
            (("", script(), heard(), 8.0), {}),
            (("t", script(), heard(), 0), {}),
            (("t", "nope", heard(), 8.0), {}),
            (("t", [{"label": "x"}], heard(), 8.0), {}),
            (("t", [dict(script()[0],
                         target_start_s=-1)],
              heard(), 8.0), {}),
            (("t", script(),
              [dict(heard()[0], confidence=2.0)],
              8.0), {}),
            (("t", script(), heard(), 8.0),
             {"fps": 0}),
            (("t", script(), heard(), 8.0),
             {"tolerance_ms": "250"}),
            (("t", script(), heard(), 8.0),
             {"captions": [{"start_s": 0,
                            "end_s": 0}]}),
        ]
        for args, kw in bad_calls:
            with self.assertRaises(ValueError):
                wordsync.wordsync_compile(*args, **kw)

    def test_svg_chapters_manifest_png(self):
        kw = {"captions": captions()}
        args = ("dawn-demo", script(), heard(), 8.0)
        svg = wordsync.wordsync_svg_text(*args, **kw)
        self.assertEqual(hashlib.sha256(
            svg.encode()).hexdigest(), PEN_SVG_SHA)
        self.assertIn("w6 steps", svg)
        chapters = wordsync.wordsync_chapters_text(
            *args, **kw)
        self.assertEqual(hashlib.sha256(
            chapters.encode()).hexdigest(),
            PEN_CHAPTERS_SHA)
        self.assertEqual(chapters.count("\n"), 8)
        manifest = wordsync.wordsync_manifest_text(
            *args, **kw)
        self.assertEqual(hashlib.sha256(
            manifest.encode()).hexdigest(),
            PEN_MANIFEST_SHA)
        self.assertIn("highlight w6 steps", manifest)
        png = wordsync.wordsync_png_bytes(*args, **kw)
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)
        self.assertTrue(png.startswith(b"\x89PNG"))


class WordsyncGateTests(unittest.TestCase):
    def report(self, **over):
        return wordsync.wordsync_report(
            wordsync.wordsync_plan(bundle(**over)))

    def codes(self, **over):
        return {f["code"] for f in
                self.report(**over)["findings"]}

    def test_good_pen_sha(self):
        report = self.report()
        self.assertTrue(report["wordsync_ready"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_COMPILE_SHA)
        self.assertEqual(report_sha(report),
                         PEN_GOOD_SHA)
        self.assertIn(
            "SHIPS", wordsync.wordsync_text(
                wordsync.wordsync_plan(bundle())))

    def test_bad_pen_sha(self):
        he = heard()
        he[-1] = dict(he[-1], end_s=9.5)
        report = self.report(licence="MIT", heard=he)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_BAD_FACTS_SHA)
        self.assertEqual(report_sha(report),
                         PEN_BAD_SHA)
        codes = {f["code"] for f in report["findings"]}
        self.assertEqual(
            codes, {"wordsync-licence",
                    "wordsync-outside"})

    def test_warn_pen_sha(self):
        sc = [dict(x, label="") for x in script()]
        he = [dict(x, label="") for x in heard()]
        report = self.report(script=sc, heard=he)
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_WARN_FACTS_SHA)
        self.assertEqual(report_sha(report),
                         PEN_WARN_SHA)
        self.assertEqual(report["findings"][0]["code"],
                         "wordsync-unlabelled")

    def test_board_status_and_failed(self):
        codes = self.codes(board={}, status="weird")
        self.assertIn("wordsync-board-undeclared",
                      codes)
        self.assertIn("wordsync-status-unknown", codes)
        self.assertIn("wordsync-output-failed",
                      self.codes(status="failed"))

    def test_empty_duplicate_block(self):
        self.assertIn("wordsync-no-script",
                      self.codes(script=[]))
        self.assertIn("wordsync-no-heard",
                      self.codes(heard=[]))
        he = heard()
        he[1] = dict(he[1], id="h1", confidence=0.3)
        codes = self.codes(heard=he)
        self.assertIn("wordsync-duplicate-id", codes)
        self.assertIn("wordsync-low-confidence", codes)

    def test_missing_timing_caption_block(self):
        he = heard()
        he[1] = dict(he[1], start_s=None)
        self.assertIn("wordsync-missing-timing",
                      self.codes(heard=he))
        self.assertIn("wordsync-caption-coverage",
                      self.codes(captions=[]))
        self.assertIn(
            "wordsync-invalid-input",
            self.codes(script="nope"))

    def test_missed_extra_drift_warn(self):
        he = heard()
        he = he[:2] + he[3:]
        he.append({"id": "h9", "label": "please",
                   "word": "please", "start_s": 7.9,
                   "end_s": 8.0, "confidence": 0.9})
        codes = self.codes(heard=he)
        self.assertIn("wordsync-missed", codes)
        self.assertIn("wordsync-extra", codes)
        he2 = heard()
        for i in range(4, 8):
            he2[i] = dict(
                he2[i],
                start_s=he2[i]["start_s"] - 0.04
                if i == 7 else he2[i]["start_s"] + 0.8,
                end_s=8.0 if i == 7
                else he2[i]["end_s"] + 0.8)
        self.assertIn(
            "wordsync-drift",
            self.codes(heard=he2, max_drift_ms=100.0))

    def test_tampered_rendered(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                title="tampered")
        report = wordsync.wordsync_report(
            wordsync.wordsync_plan(data))
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("wordsync-rendered-mismatch",
                      codes)

    def test_waiver_exact_code_reason(self):
        sc = [dict(x, label="") for x in script()]
        he = [dict(x, label="") for x in heard()]
        report = self.report(
            script=sc, heard=he,
            accepted=[{"code": "wordsync-unlabelled",
                       "reason": "labels not needed"}])
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["waived"],
                         ["wordsync-unlabelled"])
        codes = self.codes(
            script=sc, heard=he,
            accepted=[{"code": "wordsync-unlabelled"}])
        self.assertIn("wordsync-accept-no-reason",
                      codes)

    def test_check_foreign_coverage(self):
        with self.assertRaises(ValueError):
            wordsync.wordsync_check({"kind": "bisub"})
        cov = wordsync.wordsync_coverage()
        self.assertEqual((cov["total"], cov["enforced"]),
                         (7, 7))
        self.assertEqual(
            cov["guarantees"],
            ["declared", "tracked", "aligned",
             "timed", "highlighted", "captioned",
             "rendered"])


class WordsyncHandlerTests(unittest.TestCase):
    def test_measure_mode(self):
        data = bundle()
        del data["rendered"]
        out = wordsync.HANDLERS["film.wordsync"](data)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["wordsync_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_declared_mode(self):
        out = wordsync.HANDLERS["film.wordsync"](
            bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"],
                         "film.wordsync")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            wordsync.HANDLERS["film.wordsync"](
                {"board": {}})

    def test_demo_file_hash(self):
        with open("examples/wordsync_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 247)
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
            report_sha(demo["wordsync_success"]),
            PEN_GOOD_SHA)
        self.assertEqual(
            report_sha(demo["wordsync_warnings"]),
            PEN_WARN_SHA)
        self.assertEqual(
            report_sha(demo["wordsync_failure"]),
            PEN_BAD_SHA)


class WordsyncRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertEqual(len(core.HANDLERS), 273)
        self.assertIn("film.wordsync", core.HANDLERS)

    def test_plan_selects(self):
        plan = core.plan(
            "تزامن كلمة نص مسموع محاذاة إبراز "
            "wordsync alignment karaoke highlight")
        ids = [s["id"] for s in plan["steps"]]
        self.assertIn("film.wordsync", ids)


if __name__ == "__main__":
    unittest.main()
